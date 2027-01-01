# Banking form workbooks

A workbook can cover every processed issue and still lack a requested bank or amount. Before relying on the series, compare the selected reporting dates, the subjects actually found and the numerical positions supported on each date.

**Target definition BW-1.** This proposed Stratbox product provides a workbook for each selected supported form and an account of its coverage. A returned workbook, a saved edition and a copy delivered to a recipient have separate outcomes. No live access or publication follows from requesting a calculation.

## Contents

1. Define the book and its views.
2. Check three kinds of coverage.
3. Distinguish a partial book from a blocked one.
4. Reopen, hand over or replace a selected result.

## 1. What the reader requested

**BW-01 · One form per book.** The analyst can request one or several of 101, 102, 123, 135, 802 and 805 with a date scope and effective [bank or group selection under BF-03 through BF-06](../02-Publisher-coverage/08-Reporting-forms-and-registered-subjects.md). Give the outcome for each form independently. For a supported book identify the scope, definition edition and selected model for each included issue. Use the [statement expressions](../01-Statistical-objects/06-Bank-statement-formulas.md) or [direct positions under RI-01 through RI-04](../01-Statistical-objects/07-Reported-form-indicators-and-adjustments.md) as applicable. A separately calculated 134 or 803 adjustment cannot fill a workbook slot. Identify the selected order, labels, units and period basis alongside the content.

**BW-02 · Views.** Provide the dated indicators for each chosen subject. A reader must be able to identify the form, actual date or interval, subject type and registration, stable indicator, source or calculated measure, applicable unit, amount or gap, and any limit on use. A repeated title must leave the indicators distinct. A disputed duplicate of one subject, indicator and date cannot be silently reduced to a value.

For form 802 distinguish the overview of 34 top-level rows, the complete 86-position reference hierarchy and the tabular observations for further analysis. Preserve parentage, order and position identifiers across those views. The overview intentionally omits descendants. The full view must expose missing required positions even if the available amounts are identical in the two views. A table for further use must carry [sufficient detached context under CR-06 through CR-08](../04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md).

## 2. Scope in the result

**BW-03 · Separate coverage.** For every requested form make these three inquiries possible, including after a partial result. Identify the expected and actual members and the reason for each gap. Keep any count tied to its denominator.

| Inquiry | What a complete claim requires |
| --- | --- |
| Which publications were processed? | A closed selection of form and date pairs with every required issue processed on the selected revision. An open search stays open. |
| Which subjects were observed? | The required subjects identified for each applicable day, with absences, exclusions, unresolved assignments and actual model inputs distinguishable. |
| Which numbers can be used? | The two earlier conditions and qualified values for every required applicable indicator on the correct scope, with all controls satisfied. |

A selected bank can be present without a usable amount for an indicator. Distinguish no matching subject from no observation for a field, disclosure limits and an incomplete formula. A day with a model can still have missing numbers. A new complete-publication claim cannot be carried forward from the old revision. For source evidence see [BF-07 and BF-08](../02-Publisher-coverage/08-Reporting-forms-and-registered-subjects.md).

**BW-04 · Result policy.** State whether the caller requires complete publication coverage, complete numerical coverage or permits a partial selection. A stronger condition includes the weaker one. An incomplete requirement blocks the corresponding book under that condition. A valid empty issue can satisfy publication processing. It cannot provide a fabricated model date. When no eligible model remains, report the reason and withhold the book.

A caller accepting a partial result can use qualified days that survive an isolated acquisition or reader gap. Identify absent, denied and unattempted cases separately. A corrupt or contradictory input that defeats trust in the form cannot be relabelled as a missed download. A failure confined to one book need not prevent another independently supported book. A separately requested package requiring both remains incomplete.

## 3. April, May and June

**BW-05 · What is actually included.** Suppose a monthly form is selected for bank 7 on three dates. April and June supply the required amounts. A replacement May file is examined. Assume the three dates are a closed selection.

| May evidence | Consequence for the requested book |
| --- | --- |
| A valid issue contains only bank 8 | All three issues processed. Show bank 7 absent in May. The April and June models alone can meet a publication-only condition. |
| The publication could not be obtained | Two of three processed. Complete publication coverage fails. A permitted partial result must identify the missing issue. |
| Bank 7 has a model but a required field is blank | Three model dates can appear. Mark the numerical gap. A complete numerical claim fails. |
| Every required position is supported, including a real zero | Retain that zero. All three coverage claims can succeed. |
| The supplied May member is corrupt and invalidates the form | Withhold this book and identify the technical failure. |

Identify the issues that actually contributed models. Keep any absent date visible in the accompanying scope even when it supplies no column. The same two columns can also result from deliberately requesting April and June alone. Preserve the request to distinguish them.

## 4. After the first result

**BW-06 · Retained history.** A caller can request a rendering from eligible retained model results for one form, one compatible definition and one selected model per included date. Require the exact identities, supporting qualifications, actual membership and compatible rendering context. A conflict at one date needs resolution. Changing labels or display order leaves the registered set intact but changes the requested presentation. Reusing an earlier issue on a changed membership requires evidence that covers the new choice.

A saved calculation can suffice for the same rendering after a publisher file disappears. It cannot supply fresh source observations or qualify an altered formula. Recalculation needs the appropriate source observations and new definition. Rechecking physical fields additionally requires their material and correspondence. A [reconstructed DBF under DP-07](../04-Data-identity-and-reuse/07-DBF-evidence-and-transfer.md) has its own limits. A retained book alone does not provide any of those wider capabilities.

**BW-07 · Edition and recipient.** A recipient entitled to verify a book can identify the originating request, coverage and qualification, chosen edition, particular member and its actual content. A reused filename, receipt alone or matching amount is insufficient. Distinguish a missing member, changed contents, inadequate authority, incomplete evidence and a confirmed match. A readable replacement does not prove delivery of the original. A receiving party must have permission for each included observation and the evidence it receives.

**BW-08 · Interrupted and renewed work.** A direct return leaves custody with the caller unless retention was requested. Keep authorization to save, release, transfer and replace separate. After interruption or a lost reply identify which outcomes are confirmed, which failed and which require inquiry before any repetition. A repeat calculation cannot authorize a second release. Retain the earlier qualification and evidence for a permitted citation. Apply [IS-06 through IS-08](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md) to a replacement and [AR-04 through AR-07](../03-Operation-contracts/01-Analytical-requests-and-result-scope.md) to any separate effects. A short client view must preserve the limits of each claim before inviting a decision.
