# Analytical requests and the scope of a result

An analyst can calculate a quarter in a notebook and ask a colleague to check the same figure in an application. Stratbox owes both people the same analytical answer for the same supported question and evidence. Only a separate undertaking can make the answer available to the colleague tomorrow.

**Target definition AR-1.** Independent Python use and common statistical meaning are required. The following request and result conditions define the proposed offer for external banking and macroeconomic statistics. They describe the target, with no assertion about an installed version.

## Contents

1. Choose direct, notebook or application use.
2. Identify what the caller asked to obtain.
3. Judge an individual answer and a set of results.
4. Distinguish correction, quotation and a new calculation.
5. Find the limits of retention and delivery.

## 1. Three ways to ask

**AR-01 · Independent calculation.** A Python caller can use the statistical library directly or through its software development kit (SDK), including from a notebook. The SDK offers named tasks with understandable inputs, results and failure reasons. For a supported calculation over supplied observations, the caller needs no application account, chat, graphical interface, host, optional provider, Forecast installation or contact with a publisher. The result remains usable without any of them. A task that needs new source material must identify the additional dependency.

**AR-02 · Same question across clients.** An authorized application or machine caller can request a supported analytical task under the same definition. Preserve the selected series, issue and revision, population, dates, units, method and version, precision and missing-value meaning. A different display may shorten a label or round a value if the person can identify the rounding and recover the permitted underlying answer. If access permits only a summary, identify the resulting limit on use. A client cannot silently substitute a different definition.

A notebook can do both kinds of work. Evaluating supplied numbers in the kernel is direct use. Asking the application to carry out that same task creates a separate request subject to [application admission and chat scope, EA-03](../../03-Engine/01-Execution-profiles/01-Application-work-and-host-authority.md#2-when-application-work-begins). Closing the notebook has different consequences in the two cases.

## 2. What the request covers

**AR-03 · Scope of the task.** The caller must be able to tell which question, outputs and side effects they have selected. Distinguish an exact method, an explicitly allowed choice among methods and a required procedure. In the second case the answer identifies the actual choice. In the third, reaching the same number by another route fails the request. A missing required choice must lead to a request for clarification or refusal before consequential work.

A command can perform one step such as reading a table. An operation owes an independently usable outcome such as the reported amounts for a specified series. A scenario groups work for a user's purpose. A cascade can require several scenarios to yield one edition. The names alone promise no storage or publication. For each requested output, identify whether it is required, optional or useful only inside the calculation. Evidence and diagnostics are separate from the requested value.

**AR-04 · Authorized changes.** A request to calculate permits no implicit public release, overwrite, transfer or notification. A caller authorizing a change must be able to distinguish the affected edition or destination, the allowed scope of replacement and the material cost or resource limits. A change to these terms requires a fresh decision. Sharing a source read between two requests cannot extend either one's access, budget, cancellation rights or entitlement to another result.

## 3. The answer owed to each caller

**AR-05 · Observable completeness.** Account for every requested member against the set chosen before execution. Give its usable content and qualifications, or identify the failure, exclusion or remaining uncertainty within the caller's access. State which portions can be used independently. A completed step can still leave an incomplete product. A missing or withheld amount cannot count as zero. Never echo withheld input values in a failure explanation.

For a request for two individual quarterly amounts and their difference, suppose the first is 160 and the second lacks its March comparator. The caller can keep 160 if its own evidence is sufficient. The second amount and difference remain unavailable. A separate request for a complete comparison has failed its acceptance condition. Supplying an observed zero for March can change that verdict.

## 4. A change behind the sign

**AR-06 · Selection and quotation.** A reader retaining the answer must be able to identify what was selected, the definition in force and the limits on interpreting it. Distinguish an exact quotation, a repeat on the same evidence and a new selection. Identify the cutoff and basis of availability when claiming what could have been known by a date. Where that evidence is absent the figure may support a calculation on supplied values only.

Apply [the selected-quarter definition, QI-01 through QI-08](../01-Statistical-objects/01-Quarterly-increment.md) to additive calendar-year flows in millions of the same currency. Assume exact comparable closes and an unchanged scope. The difference is A less B.

| Evidence for the request | A in Q2 | B in Q2 | Difference |
| --- | ---: | ---: | ---: |
| A includes the March 100 in June 260. B includes 90 in 240. | 160 | 150 | +10 |
| A now includes a confirmed restated 130 in 260. B is unchanged. | 130 | 150 | −20 |
| The new March 130 is available. The basis included in June is unknown. | Unproven | 150 | Unproven |

The first quotation remains a statement about the first selection. If the restatement first became available in August, it cannot establish a July information set. A fresh request using the correction needs the new basis. A calculation alone changes neither an issued book nor the claim attached to an earlier forecast.

## 5. The last copy

**AR-07 · Retention and handover.** A direct, return-only calculation leaves custody of the answer with its caller. A kernel exit can remove the last usable copy. Saving a recipe preserves the question, saving a reference identifies a target, and retaining the qualified result preserves the reported answer. Only sufficient retained observations and method evidence can support a new independent calculation. A moved or missing file must be distinguishable from a failed calculation.

An application accepting custody owes [the stated continuation under EA-06](../../03-Engine/01-Execution-profiles/01-Application-work-and-host-authority.md#3-which-answer-survives). A selected [transfer service under PS-04](../../06-Plugins/01-Provider-capabilities/01-Optional-services-and-effect-evidence.md#3-after-the-service-falls-silent) can establish a destination effect. Neither promise follows from the numerical answer.
