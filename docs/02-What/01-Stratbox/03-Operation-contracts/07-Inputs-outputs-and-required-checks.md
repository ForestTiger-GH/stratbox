# Inputs, outputs and required checks

A valid regional amount can survive failure to save a workbook. It cannot survive a failed check on the region to which the amount belongs. **Each consumer needs the conditions for the particular result it will use.**

**Target definition OP-1.** Proposed contract for the inputs and outputs of supported Stratbox actions, including values supplied by the caller, temporary results and independently retained evidence. It applies to human and automated use.

## Contents

1. Name the contribution and the requested use.
2. Check values, defaults and references.
3. Establish what qualifies an output.
4. Determine which results stand together.

## 1. What does this connection mean?

**OP-01 · Named use.** Every supported action identifies each input and output by a name within that action, direction, meaning, role, admissible kinds, multiplicity, requiredness and applicable variant. A port is the connection for that named contribution. State whether order, keys, repeated occurrences, absence and an empty collection have meaning. Use the five [roles in SP-05](../04-Data-identity-and-reuse/01-Statistical-positions-and-permitted-routes.md). The same observations may be primary for the analyst and intermediate for a report.

**OP-02 · Fit for the destination.** A result can serve a receiving port only if the actual occurrence satisfies its meaning and terms. Check the relevant subject, unit, period, population, revision, precision, position, evidence, allowed use and lifetime. Declare any selection or transformation needed to make it fit. One file containing two tables is neither two independent publications nor necessarily a valid two-table input. A unit conversion cannot supply a missing territory mapping.

## 2. What was supplied?

**OP-03 · Effective arguments.** Give each option its meaning, admissible type and values, applicable default and dependence on other choices. An omission can take a declared default. An explicit empty value, false, zero or unknown has its own treatment. Refuse contradictory values, unknown options and incompatible defaults. The selected alternative must satisfy all applicable restrictions.

Suppose two optional methods accept whole-number factors from 3 to 8 and from 1 to 4. A search can describe the span 1 to 8. Only the first accepts 7. A value subject to both ranges must be 3 or 4. A common default of 2 fails the first method. A Boolean answer to a separate question is no factor.

**OP-04 · Binding to an occurrence.** Identify the supplied value or the exact producer, output, occurrence and selected part on which a consumer depends. This applies equally to parameters, targets, checks and decisions about further work. Trace a projected field to its parent and the relevant qualifications. Refuse absent, ambiguous, expired or out-of-scope references. Replacing a source object while retaining the field name cannot transfer an earlier acceptance.

## 3. What passed?

**OP-05 · Positive evidence.** For each output identify the required checks, responsible source of evidence, scope, permitted qualifications and consequence of absence, doubt or failure. A required pass needs affirmative evidence for this use. A successful invocation, a generally favourable diagnostic and a pass for another issue are insufficient. State which inputs and checks actually contributed. An unresolved control remains visible to an authorized reader even if only one number was requested.

**OP-06 · Use under a limitation.** Identify whether a qualified result is usable for the requested purpose, usable only for a named narrower purpose, unavailable or still undecided. A caller may require stricter acceptance. A caller cannot remove an essential qualification by requesting fewer fields. If only a group total is established, refuse an exact split. Protect restricted operands and any revealing explanation. See [source qualification](../02-Publisher-coverage/04-Qualifying-a-source-table.md).

| Observation | Supported conclusion | Invalid inference |
| --- | --- | --- |
| Amount 42 for one verified area, book write failed | A local calculation on the accepted amount can stand | The book was saved |
| Amount 42, area assignment unresolved | The observed text can be reported where allowed | The area's amount is 42 |
| Required amount absent, diagnostic accepted | An inquiry into the cause may be complete | The amount is zero |

## 4. Can one answer stand alone?

**OP-07 · Joint acceptance.** Declare outputs that must be established together and the agreement required across them. Withhold the joint claim while any essential member or relationship is open. A principal balance can stand without its overdue share if independently verified. An error in the common population affects both. An accepted total for one issue and a verified denominator from another cannot establish a same-issue ratio.

**OP-08 · Separate evidence of completion.** A requested check, saved group or other change can be owed without any returned value. Report its own completion evidence and the result of the enclosing request. A diagnostic may itself be the requested answer to an inspection. If returning a value fails after a write, preserve the [write outcome](14-Writes-and-repeated-attempts.md). If saving fails after independent validation, assess the [surviving value](13-Partial-results-and-withdrawal.md) on its own terms. A reference alone guarantees only the use and lifetime stated for it.
