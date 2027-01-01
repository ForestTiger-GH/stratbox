# Checking coverage and common methods

**Try the required combinations, then the common method.** Two usable regional totals may have no authorized calculation in common. A full catalogue can leave a single necessary observation unexamined.

**Target Stratbox procedure.** Apply after [identifying the economic question](12-Resolving-an-analytical-question.md). Use the actual method restriction, including any mandatory source, verification and agreement. This procedure determines which choices can proceed. It does not choose a new issue on the reader's behalf.

## Contents

1. Derive the positions independently of available values.
2. Check observed combinations and gaps.
3. Identify the eligible routes per member.
4. Test for a common route.
5. Handle conflicts, corrections and partial availability.

## 1. Which observations are needed?

**A1 · Start from the requested result.** For [UG-01](../../../02-What/01-Stratbox/03-Operation-contracts/33-Availability-for-the-requested-positions.md#1-what-is-due) write one expected result for each requested measure, series, dimension combination, interval, issue and method role. Expand each proposed method into its own input and control positions. Retain the joint keys and distinguish alternative branches from members needed together. Use an independently established list of territories and periods. If that list is unknown, identify the part for which completeness can be judged.

For [FS-05](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/05-Finding-and-fixing-a-series.md#3-what-the-displayed-period-leaves-out) and [UH-02](../../../02-What/01-Stratbox/03-Operation-contracts/34-One-method-for-two-regions.md#1-which-inputs-can-supply-the-quarter) separate the display range from every input range. A chart of April through June can require a cumulative reading from January through March and another from January through June. Requiring all input intervals to fit inside the chart discards both. Filtering only by end date still discards March. Explain the additional access before attempting it. An explicit ban on its use closes this route. A restriction on new reads may still allow a supplied qualified operand.

## 2. Are the combinations present?

**A2 · Match positions, including controls.** For [UG-02](../../../02-What/01-Stratbox/03-Operation-contracts/33-Availability-for-the-requested-positions.md#1-what-is-due) inspect the following request for three cumulative pairs.

| Area | March | June | Candidate pairs |
| --- | --- | --- | ---: |
| A | Present | Absent | 0 |
| B | Absent | Present | 0 |
| C | Present | Present | 1 |

All three names and both dates occur. Four observations fill six required positions. Only C reaches the common-origin and earlier-portion checks of the [quarter calculation](../04-Integration-and-calculation/02-Selected-quarter-calculation.md). No zero can repair A or B.

Under [UG-03](../../../02-What/01-Stratbox/03-Operation-contracts/33-Availability-for-the-requested-positions.md#2-which-evidence-has-been-examined) distinguish advertised years, scheduled issue, observed listing, retrievable material, supported reading and qualified observation. Record the time, extent and basis of the inspection, including inventory versus an actual read. Under [UG-04](../../../02-What/01-Stratbox/03-Operation-contracts/33-Availability-for-the-requested-positions.md#2-which-evidence-has-been-examined) identify confirmed zero, pending release, unchecked position, failed transfer, absence after complete inspection, unsupported interpretation, inapplicability, method conflict, contradictory evidence and restricted use within disclosure limits. On interruption keep the unchecked remainder. Use [source qualification](../03-Interpretation-and-alignment/01-Qualifying-a-source-table.md) for disputed readings.

## 3. Which routes are complete?

**A3 · Qualify each method separately.** Under [UH-01](../../../02-What/01-Stratbox/03-Operation-contracts/34-One-method-for-two-regions.md#1-which-inputs-can-supply-the-quarter) take an additive flow for which the question permits any of the following. Assume exact comparable millions and consistent territory, perimeter and dates.

| Route | Required evidence | What it establishes |
| --- | --- | --- |
| Direct | Published Q2 observation of 160 | The directly reported quarter |
| Monthly | Complete disjoint April 40, May 50, June 70 | Three monthly amounts and their sum of 160 |
| Cumulative | Matched March 100 and June 260, common January origin and verified agreement over January through March | A derived 160 for Q2 |

Start each route with all its requirements. Eliminate it when a required position fails. Mark an unresolved route separately from an impossible one. Apply shared conditions after the local checks. For [UH-04](../../../02-What/01-Stratbox/03-Operation-contracts/34-One-method-for-two-regions.md#2-which-methods-are-allowed-together) identify common sources and controls. Reconstructing increments from the same closes gives no independent confirmation. A control-only route cannot replace a required observation.

## 4. Can the regions use one method?

**A4 · Intersect eligible choices.** For [UH-03](../../../02-What/01-Stratbox/03-Operation-contracts/34-One-method-for-two-regions.md#2-which-methods-are-allowed-together) compare the actual methods, versions and parameters allowed for each member. For a uniform request keep their intersection, then verify every shared constraint on each remaining joint choice. For a permitted mixture, test the specific combination for common meaning and disclose the different derivations. Never infer comparability from agreement at 160.

For [UH-05](../../../02-What/01-Stratbox/03-Operation-contracts/34-One-method-for-two-regions.md#3-how-often-do-the-two-tests-differ-in-a-small-example) check the method screen with six independent presence flags per region. Assume no shared restrictions, all three routes authorized, every present position qualified and complete alternatives consistent. Direct requires one flag, monthly three, cumulative two. Among 64 patterns, 32, 8 and 16 qualify respectively. Exactly 1 × 7 × 3 lack all routes. Thus 43 permit at least one route.

For [UH-06](../../../02-What/01-Stratbox/03-Operation-contracts/34-One-method-for-two-regions.md#3-how-often-do-the-two-tests-differ-in-a-small-example) try every pair of patterns. Of 4,096 pairs, 43 × 43 = 1,849 permit each member individually. To count the pairs with a common method, start with 32² + 8² + 16². Subtract 4², 8² and 2² for pairs counted under two methods. Restore one pair with all three. This leaves 1,261 uniform possibilities and 588 with separate answers only. These are counts under the stated assumptions. They cannot estimate actual data availability.

## 5. What can still be returned?

**A5 · Account for a changed population.** For [UG-05](../../../02-What/01-Stratbox/03-Operation-contracts/33-Availability-for-the-requested-positions.md#3-how-much-is-available) compare the replacement with the original request. A, B, C and a separately observed country need eight cumulative closes to give four increments. A complete replacement omitting both C closes can give six of eight and three of four despite full coverage of its own smaller scope.

Under [UG-06](../../../02-What/01-Stratbox/03-Operation-contracts/33-Availability-for-the-requested-positions.md#3-how-much-is-available) suppose the earlier regional increments were 160, 150 and 60, and the country 500. The difference of 130 between country and regional sum cannot be assigned without evidence of a complete disjoint partition. A valid partial amendment might leave C in force. Unknown omission means neither withdrawal nor continuity. Under [UG-07](../../../02-What/01-Stratbox/03-Operation-contracts/33-Availability-for-the-requested-positions.md#4-which-result-may-proceed) an independent A versus B can still succeed. A ranking including C or a share requiring a recomputed complete denominator must wait.

**A6 · Resolve disagreement and decide.** Under [UH-07](../../../02-What/01-Stratbox/03-Operation-contracts/34-One-method-for-two-regions.md#4-which-decision-reaches-the-analyst) compare source identities, applicable dates, units, precision, coverage, rounding evidence, controls and applicable priority. If two estimates agree only within accuracy, that may support comparison without resolving which observation to cite. Leave the joint claim open when required agreement fails.

For [UH-08](../../../02-What/01-Stratbox/03-Operation-contracts/34-One-method-for-two-regions.md#4-which-decision-reaches-the-analyst) and [UG-08](../../../02-What/01-Stratbox/03-Operation-contracts/33-Availability-for-the-requested-positions.md#4-which-result-may-proceed) state the exact outstanding evidence, cost, rights and available next inspection. Offer independent results, a permitted smaller scope or an explicit change of terms. Retain the original limit. A monthly calculation of loan disbursements still needs every required month. A request for a published quarter still requires that publication. Recheck the affected positions after a change of access, method or issue. Keep earlier evidence on its own terms.

**FIXED.** Individual availability cannot establish a uniform route. Give A only the direct amount and B only the months. Both regional results can exist while their uniform comparison fails.

**BOUNDED_OPEN.** The analyst can authorize early exit after one acceptable common route for an existence check. A required alternatives comparison or discrepancy review needs the other checks. Show the unexamined branches. Withhold a claim that the first successful route is the only one.
