# Calculating one quarter from a fixed selection

The proposed QI-1 calculation accepts an immutable selection in the caller's Python process. It returns a complete answer or explains the obstacle without exposing input values in a diagnostic. Nothing is scheduled, retained by the library or sent elsewhere.

Use this procedure for the [single-quarter obligation](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md) in both a notebook and a direct Python application. It describes a target mechanism. The versioned current workflow has its own instructions.

## Contents

1. Prepare evidence for a specific interval and sign convention.
2. Reject unusable selections before doing arithmetic.
3. Compute a qualified amount with exact units.
4. Check the returned answer and respond to a correction.
5. Handle failure, interruption and changes of version.
6. Find the steps that satisfy each requirement.

## 1. Prepare the question and its support

**H1 · Fixed selection.** Verify your right to use the observations and retain the evidence needed for your intended use. Keep the original material in the authorized source context. Choose the supported profile QI-1 explicitly. It has no provider, network, session or workspace prerequisites. Supply only plain immutable values. Complete the selection before making the call. A mutable sheet, a callback and a query for the most recent release are unsuitable inputs.

1. Choose the year and quarter and name the full analytical basis. Include the dimensions, population, territory, effective definition, method, unit and whether a negative amount is meaningful. Resolve the names to stable identifiers before calling. Two equal labels do not establish equal meaning.
2. Identify the January reset and the evidence for it. For Q1 use only the March close. For Q2, Q3 and Q4 supply the end of the preceding quarter and the end of the requested quarter. Each total must start on 1 January. Use the actual coverage dates. Record unknown coverage honestly.
3. At each position supply the selected occurrence, its issue, revision and evidence, its own basis and scale, and a reported amount with its precision or an explicit absence state. Keep withholding distinct from an unreported value. Supply no number in either case. An entirely absent close needs a position, not a fictional occurrence.
4. For a pair give separate evidence that the earlier part in the later total still matches the earlier amount before rounding. If restated, select the revised comparator and identify the assertion covering that exact pair. When the evidence does not settle this question, submit the uncertainty. The local calculation cannot discover an adjustment hidden in an omitted source note.

The caller supplies a single selection by value. Source identifiers refer to stable scoped identities. Use opaque references suitable for the recipient. Exclude credentials, executable objects, paths requiring a read and free text from the request. The operation performs no access check on a referenced system. If use is denied, stop before submission.

## 2. Establish what can be used

**H2 · Admission.** The library checks a closed request with one year, quarter, basis and sign rule. Only the required positions can participate. An empty required position stands for absence. Reject duplicate choices, contradictory value states, invalid dates and malformed numbers before deciding whether the requested variant is supported. A value paired with a withholding marker is invalid even when the value happens to be zero. Do not copy that value into an explanation, log or arithmetic input. Error reporting uses a fixed reason and position vocabulary. It never formats supplied objects.

For this profile use Gregorian years 1–9999, Q1 through Q4 and additive totals since 1 January. Use multipliers 1, 1,000, 1,000,000 or 1,000,000,000. The normalized input in its reporting unit allows 36 integral and 12 fractional decimal places. A nearest step must be positive and a power of ten with exponent −12 through 36. A nonpositive step is invalid. A positive step outside this set is unsupported.

Check the requested variant and the representation limits, then inspect every supplied fact that can independently contradict the request. Compare each occurrence with the requested basis and dates. Look for an incomplete close, a changed prefix, an off-grid amount or a negative input under the nonnegative rule. This can refute the request even if the other position is vacant. Only after excluding such conflicts can an absent, unreported or withheld observation determine the response. A missing assertion, uncertain date coverage or unresolved change then prevents a numeric answer.

| First obstacle | Example | Safe response |
| --- | --- | --- |
| Invalid request | Two June choices or a value supplied as withheld | Correct the structure or status outside the operation. Keep the error free of input values. |
| Unsupported | A stock request or a positive step of 0.5 | Select a compatible method. Never recast a stock as a flow to pass a check. |
| Inconsistent evidence | The only supplied close ends a day early | Inspect the actual source period and supply the correct covered issue. |
| Unavailable | March withheld and earlier comparability unknown | Resolve the absence through an authorized route or leave the answer unavailable. |
| Unproven | Both amounts present and no earlier comparison evidence | Establish the common subtotal, including any restatement. |

The ordering applies to the whole selection before a winning reason is returned. The first obstacle in the table governs. Check a derived sign only once calculation is justified. For example, 20 followed by 12 without proof of a common basis gives an unproven answer. With that proof it gives a signed −8 or a nonnegative conflict. Never diagnose a negative increment from unqualified operands.

## 3. Calculate once on exact units

**H3 · Arithmetic.** Convert finite decimal quantities to exact signed integer counts of 10⁻¹³ base units. This accommodates the finest supported half step. Apply each multiplier separately, then subtract the earlier count from the later one. Q1 uses an exact opening zero. Under the nonnegative rule refuse a negative difference before exposing any number. Use no machine rounding tolerance, display format or ambient decimal precision.

For each exact operand use zero error. For a known nearest step use half the scaled step. Add the two limits and expand the nominal result by that amount in both directions. An unknown precision on either actual operand suppresses both bounds and marks the precision unknown. A known zero-width enclosure is distinct from unknown. Do not clamp a negative lower endpoint to zero. A missing precision statement does not weaken the separate tests for coverage and comparability.

For March 100 thousand at a step of one thousand and June 0.26 million at a step of 0.01 million, the operands in base units are 100,000 and 260,000. The increment is 160,000. The combined allowance is 500 + 5,000. A fresh reader must recover 154,500 and 165,500. A changed arithmetic context in a notebook cell cannot alter the answer.

## 4. Return, read and amend

**H4 · Complete delivery.** Construct one immutable answer inside the call. For a refusal include only the outcome, reason, position and a valid requested calendar interval when recoverable. For a calculation return the selection and evidence with the normalized operands, QI-1 identity, period, sign rule, nominal value, base unit, precision qualification and any bounds. Deliver the whole answer as the call's sole return. No progress message, cached amount or partial object carries this authority.

The recipient checks the chosen issues against the intended selection. Independently rescale the native amounts, add the reported increment to the earlier amount and compare with the later amount. Check precision from the original steps and verify the assertion references separately. The inverse sum cannot identify a wrong issue. Hold a discrepant answer out of further use. If source evidence is gone, retain the narrower arithmetic explanation. If permission to read is gone, do not inspect the old answer.

For a correction keep the earlier answer intact while permitted. Prepare a separate selection, re-establish comparison evidence for the revised pair and repeat. Compare both occurrence identities and their support even if the differences are equal. A new interpretation with unchanged digits can defeat use of an earlier result without altering the earlier calculation.

## 5. Failure and operating limits

**H5 · Isolation.** Each call borrows immutable inputs and owns temporary state until return or unwinding. Calls share no mutable selection, result slot or history. Correlate by the individual call. A notebook variable can still contain an older answer when a new expression raises. Associate the receiving slot with the new request before invocation and read it only after normal return on that call. Match a refusal by the call and any recoverable interval. Compare a calculated answer with the requested selection before using its value.

| Event | Action |
| --- | --- |
| Cancellation, interruption or resource failure during a call | No completion is demonstrable without a normal return. Discard local partial work. Correct the resource constraint or cancellation condition and repeat the same selection if still authorized. |
| Caller leaves after computation, before keeping the answer | There is no library receipt to retrieve. Use the original selection to recalculate. An external write or notification needs its own inquiry before any repetition. |
| Caller receives an old answer after changing selection | Compare against the original request. Keep it separate from the current question. Do not replace the new answer based on arrival order. |
| Version support changes | Keep the profile with the answer. Preserve its meaning on read. If the matching evaluator is unavailable, stop exact replay. Another profile creates a new calculation even when it prints the same digits. |

Release temporary references at exit. An authorized recipient decides retention, correction notices and disposal of its own copies. Local cleanup cannot erase a retained notebook output. No automatic retry, background polling, delivery guarantee or application cancellation protocol belongs to this call. On retirement remove the call from new use while preserving retained profile information under the recipient's retention obligations.

**Design freedom.** H1–H5 are FIXED for the proposed profile. Input scanning takes work proportional to the supplied representation. At most two normalized amounts enter the calculation. One converted magnitude is below 10⁴⁵ base units and each enclosure endpoint is below 3 × 10⁴⁵ in absolute value. Exact integer arithmetic therefore needs at most 59 decimal digits for these final counts. The representation of identifiers and temporary copies affects memory. An exhausted process can interrupt the call. The bounds concern arithmetic width. They supply no latency guarantee or memory reservation.

The library owner has BOUNDED_OPEN choice of private storage for the exact counts and validation intermediates. Each choice must preserve the range, operation order where observable, fixed error vocabulary, evidence, call isolation and full-return boundary. Compare extreme opposite signs, half the smallest step, competing errors and interleaved calls under changed decimal precision. A proposed cache, automatic substitution, alternate error ordering across classes or partial delivery changes a protected behavior and requires a new review.

## 6. Which steps satisfy each requirement?

Start with the question a reader needs to settle. For example, a refusal can protect a withheld amount only if the check at admission also governs the explanation at return. The links in the first column open the governing requirements. The step numbers lead back to the actions in this procedure.

| Requirement | Steps | How the procedure meets it |
| --- | --- | --- |
| [QI-01 · Direct use](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#1-one-series-one-year-one-quarter) | [H1](#1-prepare-the-question-and-its-support), [H3](#3-calculate-once-on-exact-units), [H4](#4-return-read-and-amend), [H5](#5-failure-and-operating-limits) | The same inputs travel with either local call. Exact arithmetic and an isolated return let a notebook and a Python application recover the same qualified answer without consulting a service. A client showing it keeps the unit, period, qualification and selection together. |
| [QI-02 · Exact selection](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#1-one-series-one-year-one-quarter) | [H1](#1-prepare-the-question-and-its-support), [H2](#2-establish-what-can-be-used), [H4](#4-return-read-and-amend) | The caller fixes each occurrence and its basis. The library checks those facts and returns the selected evidence with a calculated answer. Replacing a source during the call cannot change the selection. |
| [QI-03 · Required observations](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#2-calendar-and-quantity) | [H1](#1-prepare-the-question-and-its-support), [H2](#2-establish-what-can-be-used), [H3](#3-calculate-once-on-exact-units) | An evidenced January reset supplies the opening zero for Q1. For later quarters the date checks and the shared subtotal must justify the subtraction. A gap in monthly publications alone need not prevent it. |
| [QI-04 · Units and sign](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#2-calendar-and-quantity) | [H1](#1-prepare-the-question-and-its-support), [H2](#2-establish-what-can-be-used), [H3](#3-calculate-once-on-exact-units), [H4](#4-return-read-and-amend) | The chosen sign rule governs both inputs and the increment. Check the units and scales, convert each amount separately and return the result in the base unit. For a supported pair of 20 and 12, the sign rule decides between −8 and a conflict. |
| [QI-05 · A complete answer](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#3-outcomes-and-exclusions) | [H2](#2-establish-what-can-be-used), [H3](#3-calculate-once-on-exact-units), [H4](#4-return-read-and-amend) | Resolve obstacles across the entire selection before calculating. Check the derived sign before releasing a number. A supplied value marked as withheld is rejected at admission and stays out of the explanation. |
| [QI-06 · Qualification](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#4-precision-and-revisions) | [H2](#2-establish-what-can-be-used), [H3](#3-calculate-once-on-exact-units), [H4](#4-return-read-and-amend) | Check each stated step and grid before combining the scaled half steps. The return distinguishes zero rounding allowance, a positive bound and unknown precision. |
| [QI-07 · Reproducible selection](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#4-precision-and-revisions) | [H1](#1-prepare-the-question-and-its-support), [H3](#3-calculate-once-on-exact-units), [H4](#4-return-read-and-amend) | Carry the original occurrences, evidence and precision through conversion. The reader can repeat the arithmetic and detect a changed issue even when the answer has the same digits. |
| [QI-08 · Local result](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#5-effect-and-lifetime) | [H1](#1-prepare-the-question-and-its-support), [H4](#4-return-read-and-amend), [H5](#5-failure-and-operating-limits) | Use immutable inputs and separate temporary state for each call. Only a complete return answers that request. A failed notebook call can leave a previous value on screen. Retrying the calculation grants no authority to repeat a surrounding write. |
