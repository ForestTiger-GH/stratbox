# Validating SME register counts

**Choose the evidence profile before reducing the columns.** A legal microenterprise count can require four, seven or more reported values depending on the question and its checks.

**Target Stratbox procedure.** For a dated Federal Tax Service SME statistics response or its qualified selection. One unit counts one registered subject. Preserve the difference between checking a subtotal and estimating one.

## Contents

1. Bind the question to reported roles.
2. Check the returned population.
3. Select controls and their evidence.
4. Read exact counts.
5. Explain what passed.

## 1. Which class and size?

**A1 · Use the [SM-01](../../../02-What/01-Stratbox/02-Publisher-coverage/14-SME-register-counters-and-controls.md#1-choose-a-class-and-size) member table in both directions.** Select the class and size independently. Resolve the English or Russian concept, then match the source spelling or its qualified compact alias. A search for micro alone leaves legal M04, entrepreneur M07 and calculated M10. For corporate micro use M04 from `cnt_ul_micro`. Treat `mini` as small and `normal` as medium. Reserve M10 through M12 for [calculation](../04-Integration-and-calculation/21-Calculating-and-disclosing-register-measures.md). Keep legal SMEs separate from the population of form 1-YUR.

## 2. Is this a single snapshot?

**A2 · Qualify the entire dated response.** For [SM-02](../../../02-What/01-Stratbox/02-Publisher-coverage/14-SME-register-counters-and-controls.md#2-establish-the-source-row) require a nonempty collection within the agreed limits. Check every row's `stat_date` for the chosen day, month, year and midnight. A second date outside the selected region still defeats the single-snapshot claim. Midnight identifies the representation. Date availability needs [publication evidence](../02-Collection-and-decoding/11-Finding-dated-FNS-register-material.md).

For [SM-03](../../../02-What/01-Stratbox/02-Publisher-coverage/14-SME-register-counters-and-controls.md#2-establish-the-source-row) read integer `cnt_level`. Require a usable label. Prefer nonempty `cnt_name`, retain `name` and expose disagreement. At level 0 require `ssrf` as one to three decimal digits in text. Preserve 01. At levels 1 and 2 use the published district and country labels respectively. Reject duplicate native identities at a level or unresolved conflicts. A code usable on input may still require an additional territorial decision for the destination.

## 3. Which values must I obtain?

**A3 · Expand the required equalities.** Use the four exact equations of [SM-05](../../../02-What/01-Stratbox/02-Publisher-coverage/14-SME-register-counters-and-controls.md#3-identify-the-arithmetic-check) at one geography, perimeter, date and edition. Start with the requested results. Add any explicitly requested checks. Under [SM-06](../../../02-What/01-Stratbox/02-Publisher-coverage/14-SME-register-counters-and-controls.md#3-identify-the-arithmetic-check) apply the following rules to the original selection before adding supporting operands.

| Selection | Mandatory evidence |
| --- | --- |
| Standard, any legal member M02 or M04–06 | Q1 with reported M02 and all three legal sizes |
| Standard, any entrepreneur member M03 or M07–09 | Q2 with reported M03 and all three entrepreneur sizes |
| Standard, M01 | Q4 with M01 and all six sizes |
| Standard, all three totals requested | Also Q3 with those three published totals |
| Declared regional R4, even for one output | Q4 with all seven regional fields |

Take the union by role. For standard M01 and M04–09 the checks require all nine inputs. Q3 is not mandatory solely because supporting fields bring the input count to nine. Expose a known conflict even outside the mandatory list. For R4 plus an explicit Q1 require the additional reported legal subtotal with matching evidence. Refuse to certify Q1 from the reduced table alone.

## 4. How do I read a selected field?

**A4 · Inspect original keys before converting.** For [SM-04](../../../02-What/01-Stratbox/02-Publisher-coverage/14-SME-register-counters-and-controls.md#2-establish-the-source-row) identify row, field, literal, edition and role. Preserve a missing key, present empty or null, protection mark, invalid token and purposely unselected field as distinct states. Attribute a dash, ellipsis or x used for protection accordingly. Keep unfamiliar fields outside the measures.

For a reported value require an exact integer token or canonical unsigned integer string, 0 to 999999999999999999 inclusive. Preserve zero. Reject Boolean, fractional or inexact conversion, signed strings and padded count strings. Thus the same text 01 allowed as a territory code fails as a count. Keep exact integer arithmetic through the sums even if a diagnostic sum exceeds the input limit.

## 5. What can I rely on?

**A5 · Calculate each difference from reported operands under [SM-07](../../../02-What/01-Stratbox/02-Publisher-coverage/14-SME-register-counters-and-controls.md#4-tell-a-control-result-from-a-complete-answer).** Keep zero, nonzero and unavailable distinct. For each equality subtract the right side from the left. With full evidence Q4's difference must equal the sum of Q1, Q2 and Q3 differences. Check the audit calculation if this relation fails. Even if it holds, cancellations can conceal two wrong subtotals.

With legal sizes 6,3,1 and entrepreneur sizes 5,4,1 the grand total 20 passes Q4. Reported class totals 11 and 9 pass Q3 but fail Q1 and Q2 by +1 and −1. Preserve the conflicts. Never substitute two reconstructed tens. Conversely a swap inside a size triple preserves all four equations. Verify the size captions independently.

Under [SM-08](../../../02-What/01-Stratbox/02-Publisher-coverage/14-SME-register-counters-and-controls.md#4-tell-a-control-result-from-a-complete-answer) compare expected and observed level, territory and field combinations. A missing territory can leave every computed equality true. Show the selected results, required controls and wider snapshot coverage separately, including which [checks survive projection](13-Preparing-and-reusing-register-records.md).

**FIXED.** A failed required check blocks unqualified reliance in its scope. An unavailable check supplies no direct verdict.

**BOUNDED_OPEN.** Use the full or explicitly reduced evidence profile. Compare the same seven outputs and add a single explicit check to distinguish them.
