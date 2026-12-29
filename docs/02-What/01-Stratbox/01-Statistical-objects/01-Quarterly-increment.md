# Quarterly increment from selected cumulative amounts

An analyst who has selected the March and June closes can ask Stratbox for the amount attributable to April through June. The proposed answer includes the difference of the reported amounts, the conditions under which it can be used and enough evidence to repeat the calculation. A missing comparator leaves the result unavailable even if the June amount looks plausible.

**Target definition QI-1.** This is a proposed direct calculation in the statistical library. It makes no claim about availability in an installed release. The obligations below apply together to one request. They can be used to judge a result without knowing the implementation.

## Contents

1. Identify the exact question, the parties and the evidence they supply.
2. Distinguish the four quarters and the two permitted sign conventions.
3. Recognize which answers contain a usable amount.
4. Interpret precision and compare revisions.
5. Establish what persists when the caller leaves.

## 1. One series, one year, one quarter

**QI-01 · Direct use.** A Python or notebook user can ask the question locally with the observations already at hand. Starting an application, selecting an extension, contacting a publisher or installing a forecast service must be unnecessary. Another authorized caller presenting the same request under QI-1 is entitled to the same analytical answer. A client showing that answer must preserve the unit, qualification, period and selection. This rule specifies no remote access entitlement.

**QI-02 · Exact selection.** The analyst chooses the calendar year, quarter, measure, population, territory, other dimensions, method and definition in force, base unit including currency where applicable, and sign convention. Together these identify the requested series and period. The source of a close is an identified observation in a specific release and revision, with its own evidence reference, actual inclusive coverage, quantity definition, status, reporting scale and precision. An equal number or identical filename cannot substitute for that observation.

The caller supplies the selection and is responsible for permission to use it, authenticity, interpretation of the source and any claim about historical availability. Stratbox is responsible for checking the supplied facts for completeness, consistency and suitability for this calculation. A missing claim about the basis cannot be treated as confirmation. The answer remains conditional on the supplied evidence even when all checks pass. The calculation grants no rights, resolves no competing releases and certifies no cutoff or latest issue.

## 2. Calendar and quantity

**QI-03 · Required observations.** The amount is additive over disjoint days. Each total starts at the confirmed 1 January reset in the same Gregorian year (1 through 9999). A closing date includes that entire day. The opening comparator is the total through the day immediately preceding the requested interval.

| Quarter | Requested interval | Opening comparator | Closing total |
| --- | --- | --- | --- |
| Q1 | 1 January through 31 March | Zero from the reset | 31 March |
| Q2 | 1 April through 30 June | 31 March | 30 June |
| Q3 | 1 July through 30 September | 30 June | 30 September |
| Q4 | 1 October through 31 December | 30 September | 31 December |

For Q1 the reset replaces an observation. No December value participates. For the other quarters the earlier portion of the closing total must be on the very basis represented by the comparator. Require an explicit, evidenced assertion that it is unchanged or that the selected comparator already reflects the restatement. Matching series names and equal units alone cannot settle this. A change to the earlier subtotal with no corresponding restated comparator precludes the calculation. The assertion concerns the underlying measurement before reporting precision.

Exactly one selection per required observation suffices. The publication frequency can differ between issues if their actual coverage and the common basis hold. Neither a full monthly sequence nor a published quarter total is an input to this question. A half-year headline, a three-month decomposition, a stock change and an estimate of gross activity require separate questions.

**QI-04 · Monetary and other additive units.** Express the reported amounts in the requested base unit. A reporting multiplier of one, one thousand, one million or one billion changes scale only. Conversion between currencies, changes of unit definition and interpolated closes are outside this calculation. For each supplied numeric amount support either sign with up to 36 integral and 12 fractional decimal places in its reporting unit. Leading integer zeroes and trailing fractional zeroes carry no numerical weight. The reporting step, if given, is separate. A supported result must retain every place needed after conversion and subtraction even when the answer exceeds the input width.

| Convention | Permitted observations and increment | Discriminating case |
| --- | --- | --- |
| Signed | Negative, zero and positive | A cumulative net balance of 20 followed by 12 gives −8. |
| Nonnegative | Both cumulative amounts and the increment must be at least zero | For gross issuance the same pair is inconsistent. Returning zero or taking an absolute value would conceal the conflict. |

The convention governs the reported amounts and their nominal difference. A sign violation does not diagnose the reason. A change of measurement, previously revised activity and insufficient reported precision deserve investigation.

## 3. Outcomes and exclusions

**QI-05 · A complete answer.** Only a calculated answer contains a quarterly amount. For an intelligible request identify the period and affected observation or shared premise, and explain the decisive obstacle. A malformed request must be identifiable as such even when its period cannot be read. Across **all** outcomes, a withheld amount must never be disclosed or used to infer another amount. This includes malformed submissions, explanations and diagnostics. Describe an offending position and condition without echoing any submitted value. For example, when a caller mistakenly supplies a number for a withheld March close, report conflicting status and amount for March. Do not reproduce the number.

Use the first applicable row.

| Outcome | Condition | Reader consequence |
| --- | --- | --- |
| Invalid request | Contradictory structure, duplicate choice, extra operand, invalid date or malformed number | Correct the submission. Two copies of the same close still count as two choices. |
| Unsupported | A well-formed request outside the calendar, quantity, representation or scale limits | Choose another method or supply a supported representation without altering meaning. |
| Inconsistent | Supplied evidence contradicts the required calendar, measurement basis, completeness, reset, unit or sign convention | Reconcile the conflict. A known 29 June end cannot be used for Q2. |
| Unavailable | A required close or its amount is absent, unreported or withheld | Identify the affected position and distinguish the reported reason from simple absence. |
| Unproven | No stronger obstacle applies and necessary evidence is unknown or insufficient | Identify what would establish the missing premise. No provisional quarter is owed. |
| Calculated | All requirements above hold | Return the reported closing total less the comparator in the base unit, including a real zero. |

An unsupported quantity includes a rate or a stock requested as such. Presenting a stock as evidence for an otherwise supported additive flow contradicts the request. A known missing final day contradicts complete coverage even if the amount is withheld. A supplied amount marked withheld or otherwise missing is an invalid request. An explicit statement of unknown coverage, reset or earlier comparison basis is a lack of proof.

Only facts actually supplied can establish a conflict. An absent observation cannot itself contradict a date or sign. A sign check on the increment requires two comparable numeric amounts or a confirmed reset and a closing amount. An unproved comparison cannot license subtraction. A second defect need not be reported before the first is resolved.

For Q2, March 100 and June 260 give 160. March zero gives 260. Removing March leaves the increment unavailable. Presenting 100 without justification that the earlier part still agrees leaves it unproven. A note that June now includes 130 for January through March directly contradicts the old 100 basis. Select a comparable restated 130 with evidence to obtain 130 for Q2.

## 4. Precision and revisions

**QI-06 · Qualification.** The result is exact arithmetic on the reported inputs. Distinguish an exact input from one rounded to a known nearest decimal step and one of unknown precision. A missing statement of precision counts as unknown. Preserve the reported figures. If both input errors are bounded, give a conservative inclusive enclosure using their combined absolute limits. An exact input and the reset each contribute zero. A rounded input contributes half its step in base units. Supported steps are powers of ten from 10⁻¹² through 10³⁶ in the reporting unit. A reported value off the stated grid is inconsistent. A nonpositive step is invalid. Other positive steps are unsupported. With unknown precision in either operand, give the nominal answer with unknown error bound. Neither qualification guarantees source accuracy.

For example, June 0.26 million rounded to 0.01 million and March 100 thousand rounded to one thousand yield 160,000 base units. The bounds are 154,500 and 165,500. An interval crossing zero does not establish a direction of change. Even under the nonnegative convention the enclosure describes the rounding calculation before any inference about feasible values.

**QI-07 · Reproducible selection.** A calculated answer must identify QI-1, the requested series, dates, interval and sign convention, the selected occurrences and their evidence, the reset or earlier comparison basis, reported inputs, scales, precision, converted operands and qualified result. A reader retaining the answer can reconstruct the stated arithmetic and identify its premises without another lookup. A reference to missing source material still limits independent confirmation.

With March 100 fixed, a new June issue of 270 yields 170. Replacing March with a compatible 110 as well restores 160. Both changes require a distinct selection record. A change of issue alone also changes the record, even with no numerical difference. No change overwrites what the earlier answer meant.

## 5. Effect and lifetime

**QI-08 · Local result.** One completed direct request yields one complete answer to its caller. The calculation leaves the inputs intact and makes no durable change, publication or notification. Results of simultaneous calls must stay separate. A failed or interrupted delivery supplies no usable partial answer. The caller may repeat the calculation on identical inputs without repeating a write. This permission extends only to the calculation itself.

The caller decides whether to retain a returned answer under the applicable access rules. After the last copy disappears there is no promised lookup. An old answer can explain the old selection after a correction. Any claim that it remains appropriate for a new use requires a fresh check of the selection and permissions.
