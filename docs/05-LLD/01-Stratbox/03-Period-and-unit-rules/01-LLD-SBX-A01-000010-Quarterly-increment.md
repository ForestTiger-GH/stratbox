# LLD-SBX-A01-000010 · Quarterly increment on a closed selection

**Subtract only after proving which earlier subtotal the closing figure contains.** The proposed QI-1 evaluator accepts a January reset and one close for the first quarter, or the reset and two closes for a later quarter. Only a calculated answer contains an amount. The [quarterly obligation](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#1-one-series-one-year-one-quarter) and [direct procedure](../../../03-How/01-Stratbox/04-Integration-and-calculation/02-Selected-quarter-calculation.md) apply equally inside a notebook and a Python application.

A revised March figure of 130 and a June figure of 260 give a second quarter of 130 when June includes the revised first quarter. Keeping the former March figure of 100 would silently add 30 to the quarter. The evaluator asks for evidence about this specific pair.

[Direct dependencies](02-Quarterly-increment-dependencies.md#lld-sbx-a01-000010) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000030#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000030m01) · [R02](#lld-sbx-a01-000010r02). Owns the sole disposition from the closed input through signed arithmetic, limits and return for every supplied quarter.
- Contributes [ARC-SBX-A01-000010#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000010m03) · [R05](#lld-sbx-a01-000010r05). Returns that call's record to its own caller when reached through the request boundary.

## Contents

1. Close the selection and distinguish evidence from a value.
2. Select a safe answer when several things go wrong.
3. Compute a difference and its inclusive limits.
4. Deliver once and retain the meaning of the return.
5. Check the decision with competing cases.

## 1. Close the selection

### LLD-SBX-A01-000010#I01

**One result belongs to one complete selection.** The analytical request boundary accepts the intended use and the prepared values. The quarter evaluator owns the entire disposition, including which refusal wins. It has no authority to discover a later issue, recover an omitted amount, inspect a referenced system, change an edition or settle an external write. The caller establishes the right to supply the inputs and receive the result before invocation. Stop there if the right is absent. A caller publishing the answer must establish a separate permission at release.

### LLD-SBX-A01-000010#R01

**FIXED for this proposed profile.** Read one immutable value with the following fields. A tagged alternative carries exactly its own fields. Validate structure without invoking submitted behavior. Distinguish an empty position, an omitted assertion and a contradictory object. This is a contract for values passing into the evaluator. Reading a source file belongs outside it.

| Part | Meaning and comparison |
| --- | --- |
| Question | Profile, calendar, integer year and quarter, quantity kind, series basis and sign rule. Signed and nonnegative are distinct. Distinguish integer tags from truth values. |
| Series basis | Stable measure, population, territory, effective definition, method, base unit including currency where applicable and a finite map of dimension names to values. Use nonempty opaque identifiers scoped by their naming authority. Compare scope and identifier exactly, with no case folding or label substitution. Dimension order is immaterial. A repeated key is invalid. |
| Reset | Confirmed on 1 January of the selected year with evidence, contradicted, or unknown. The year, day and evidence must refer to this basis. |
| Positions | A finite selection of closing and, for Q2–Q4, opening roles. One occurrence at most per role. A missing required role or a single empty role denotes absence. An opening role in Q1 is extra. |
| Occurrence | Source, issue, revision, observation identity, evidence reference, actual basis and quantity kind, inclusive start and end, completeness, reporting multiplier, tagged amount and precision. Preserve the observed interval separately from the publication label. Explicit unknown evidence can occupy a field. |
| Amount | Reported with exactly one finite decimal, withheld without a value, unreported without a value, or no amount supplied. A reported tag promising a value but carrying none contradicts its shape. |
| Precision | Exact, nearest with one decimal step in the native reporting unit, or unknown. Omission means unknown. A second precision tag or an extraneous step is invalid. |
| Earlier subtotal | Q2–Q4 require unchanged or already restated, with evidence tying **both** selected occurrence identities to that assertion. Changed and unreconciled is a conflict. An unresolved comparison supplies no proof. Q1 has no earlier subtotal assertion. |

The [selection owner](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#1-one-series-one-year-one-quarter) resolves authenticity and availability as of any requested cutoff before this call. No implicit cutoff exists here. A missing evidence reference or unresolved identifier cannot support success. Distinct known identities of the compared series contradict a claimed match. A release or revision difference alone is allowed. Reusing the same scoped occurrence for contradictory periods is inconsistent.

For a numeric value use sign, a nonempty finite sequence of integer digits and optional fractional digits. The sign of zero normalizes to positive. Keep the native report with its precision. Disregard leading integral zeros and trailing fractional zeros for range tests. External readers must map exact values to this form without approximate conversion. Reject a malformed decimal as invalid. A well-formed alternative numeric representation outside this contract is unsupported. Do not treat a string containing a display unit as a numeric field.

## 2. Resolve refusal before disclosure

### LLD-SBX-A01-000010#R02

**FIXED order.** Use the [whole-request priority](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#3-outcomes-and-exclusions) below. Inspect all relevant positions within a class before advancing. Among faults of equal class choose the first position in the order question, reset, opening, closing, pair, then the first applicable reason in the row at that position. Use the role being checked for a single occurrence and pair for a cross-observation claim. A missing opening observation cannot itself prove a wrong opening date.

| Priority and outcome | Ordered reasons and action |
| --- | --- |
| 1 Invalid request | Shape, duplicate, extra, status conflict, invalid date, malformed decimal, nonpositive step. At a withheld or unreported tag check only the presence of the amount field. Any payload there is a status conflict. Never inspect, format, compare or convert it. |
| 2 Unsupported | Profile, calendar, year range, quantity, sign mode, representation, scale, digit range, step range. A well-formed stock question stops here. A requested quarter outside 1–4 is an invalid question shape. |
| 3 Inconsistent | Reset, period, completeness, quantity, basis, unit, grid, input sign, earlier subtotal. Inspect each supplied fact independently even if another role is empty. A stock supplied for a flow or evidence explicitly referring to a different pair fails here. |
| 4 Unavailable | Absent position, absent amount, unreported, withheld. Identify the affected role. Do not attempt to infer the missing number. |
| 5 Unproven | Reset, occurrence identity, evidence, period, completeness, quantity, basis, unit, scale, earlier subtotal. Use this row for an unknown required premise after all stronger tests. Unknown precision alone is allowed. |

A position with an ill-formed container yields shape without inspecting its payload. Within a duplicate role the structural fault takes precedence over that role's contents. Use a valid independent question header to compute the requested interval even when a position is invalid. Otherwise omit the interval. Report only the class, the fixed role and reason above, and that recoverable interval. No submitted label, source reference, free text, value dump or diagnostic traceback containing a submitted object may escape.

Use the [Gregorian interval table](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#2-calendar-and-quantity). Day validity precedes matching. Year zero or a year above 9999 is out of profile. For an in-range year apply the leap rule divisible by four except centuries unless divisible by 400. Each known start must be 1 January. Each known end must match its role's full last day. A known missing day defeats the claim even for a withheld close. For a confirmed reset the opening value of Q1 is exact zero. A missing reset is unproven. A disproven one is inconsistent. Only after these tests may a **derived** sign conflict replace success.

## 3. Compute without a rounding context

### LLD-SBX-A01-000010#R03

For each supplied number retain its signed integer coefficient c after normalization and its fractional digit count f. Check the [native limits](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#2-calendar-and-quantity) of 36 integral and 12 fractional places before forming the scaled count. Let m be the multiplier 1, 1000, 1000000 or 1000000000. In units of one ten-trillionth of the base unit calculate

- X = c × m × 10^(13 − f).
- For a nearest step 10^e require −12 ≤ e ≤ 36. A positive non-power of ten is unsupported. The scaled step is S = m × 10^(13 + e). Require a zero remainder of X on division by S. Its allowance is S / 2, always integral.
- Exact and reset contribute zero. Unknown precision contributes an unknown allowance.

Use the grid and input sign checks during R02 even if no pair survives. A grid test requires a number and known step. It can be done in native units if the multiplier is unresolved. After R02 calculate D = Xclosing − Xopening. For nonnegative use, a negative D returns inconsistent, pair, increment sign, with no number. For signed use preserve the sign. Use D itself for a zero result.

### LLD-SBX-A01-000010#R04

Apply the [reporting limits](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#4-precision-and-revisions) before any display rounding. With two known allowances use B = Bopening + Bclosing and return the closed interval [D − B, D + B]. Mark zero B exact on reported inputs and positive B bounded. With an unknown allowance return D, mark unknown and omit both endpoints. Keep a negative lower endpoint even under a nonnegative convention. An interval containing zero cannot establish a strict direction from rounding information alone.

The triangle inequality gives an enclosure without an independence assumption. Using the larger allowance alone loses possible opposite errors. Expose counts as exact decimal values by shifting the point left thirteen places, with the common base unit. Strip insignificant fractional zeros only for the numeric value. Keep the original reporting scale and precision with the evidence.

## 4. Deliver and survive interruption

### LLD-SBX-A01-000010#R05

Build the [complete record](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#4-precision-and-revisions) in call-local storage. Return the selected profile, question, interval, original occurrences and assertions with their support, native amounts, scales and precision, converted operands, unit, D and its qualification. For Q1 mark the opening as a reset. Preserve a new selection even when the answer repeats. The refusal variant contains only the R02 fields. Both variants are immutable.

Normal return is the only handoff. No partial amount, external effect or lookup survives on behalf of the library. On interruption or exhaustion drop temporary references and leave the caller without a completed result for this call. Keep separate receiving slots for outstanding calls. Do not read an earlier notebook variable as this call's answer. A fresh authorized invocation may repeat the [local calculation](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#5-effect-and-lifetime). Reconcile any surrounding write independently.

**BOUNDED_OPEN.** The evaluator owner may use arbitrary-precision integers or checked fixed-width storage spanning the whole required range. Each absolute converted amount is below 10^45 base units. Each absolute endpoint is below 3 × 10^45, hence below 3 × 10^58 counts. A signed 64-bit count fails. A signed 200-bit count suffices for these normalized operations since 2^199 exceeds 3 × 10^58. Preserve leading-zero handling and test before multiplying out-of-range values. A fixed number of passes over the finite input terminates. Scan digits with counters saturated just above the accepted width while tracking trailing zeros. Compare dimension maps by canonical ordered keys, using sorting if necessary. With N supplied symbols and d dimension entries a comparison sort can use O(N log(d + 2)) symbol work with balanced merging and O(N) space including retained input. Arithmetic after normalization has fixed maximum width. No deadline or successful allocation is promised. Reopen for a wider scale, another rounding law, mutable inputs or a requirement to retain results.

## 5. Distinguishing checks

### LLD-SBX-A01-000010#V01

**Challenge admission.** In an otherwise qualified Q2 selection give March a withheld tag with an attached field and June an unsupported scale. Expect invalid request at opening for status conflict. Change only the forbidden payload, including to a nonnumeric object. The public answer remains identical and the payload must stay unread. Remove that field and restore the scale but end June on 29 June. Expect inconsistent at closing for period. Restore the date and omit the prefix proof. The withheld opening still wins. Replace it with a reported 20 and supply June 12. The pair is now unproven. Establish the matching prefix. Signed yields −8 and nonnegative yields a pair conflict. Inspect each branch for absence of partial amounts.

### LLD-SBX-A01-000010#V02

**Challenge arithmetic.** With March 100 thousand nearest one thousand and June 0.26 million nearest 0.01 million, independent rescaling gives 260000 − 100000 = 160000. The lower extreme uses 255000 − 100500 = 154500. The upper uses 265000 − 99500 = 165500. Changing only March precision to unknown removes both bounds. A Q1 zero nearest 10^−12 at scale one gives counts −5 and +5 around zero. A Q1 exact zero gives [0, 0]. A reported 1.25 nearest 0.1 fails the grid. Test upper width with opposite signed 36-digit integers at scale one billion. Recover the closing count by adding the opening count to D without changing precision.

### LLD-SBX-A01-000010#V03

**Challenge isolation and identity.** Interleave calls for (100, 260) and (110, 270) on supported Q2 pairs. Finish the second first. Each result is 160. Inspect the two different occurrence pairs, then interrupt the first immediately before handoff on a repeat. Only the second slot may contain a fresh completed result. Repeat with no initialized SDK, provider or accessible edition. A changing external issue cannot change either answer. Recovering a nominal sum alone would miss a substituted March release.
