# Determining readiness

A service reports “ready”. The requested operation requires reading a large issue in bounded portions. **The service can be available and still lack that operation.** The caller needs an answer at the scope of the intended use.

**Target definition PR-1.** Proposed operation assessment for [PS-02](../01-Provider-capabilities/01-Optional-services-and-effect-evidence.md). Applies to a direct caller, an application or a machine entrusted with a permitted assessment. A finding about readiness does not authorize an effect.

## Contents

1. What did the check cover?
2. Which checks cost something?
3. Why did the answer change?
4. Which finding controls a decision?

## 1. What did the check cover?

**PR-01 · Subject.** Identify the requested action, actual argument choices, affected occurrence, selected supplier, operation, resource, setting, environment and guarantee examined. Distinguish the definition the caller consulted from the implementation that could serve the use. One action may require different operations for different arguments. Multiple actions may use one service.

**PR-02 · Extent.** Identify what was required, examined, excluded, deferred, conditional or left unknown and the reason and time for each material finding. A report ending after a named task can still lack the last operation check for that task. A summary indicating no reported failures cannot convert an unexamined obligation into a pass.

## 2. Which checks cost something?

**PR-03 · Evidence level.** Distinguish inspection of a declaration, observation of a selected implementation, an authorized connection check, a trial on controlled material and evidence of the actual requested operation. A trial requiring creation, reading and removal has its own costs, permissions and remaining effects. Discovery grants no automatic permission for such a trial.

**PR-04 · Limits on transfer.** A successful trial on a small object in one collection may establish an operation there. It cannot alone establish size limits, simultaneous use, permission at another location or cleanup after an interrupted change. A required check that cannot be performed within the permitted budget remains outstanding under [RV-04](../../01-Stratbox/03-Operation-contracts/10-Review-before-authorizing-work.md).

## 3. Why did the answer change?

**PR-05 · Partial knowledge.** An assessment can confirm the role and leave the operation unresolved. Distinguish a usable capability with a limitation, a known unsupported request, a temporary outage, a refused use and insufficient information. An invalid or contradictory report is insufficient evidence of readiness. A separately established prohibition remains effective.

| Same request for a bounded stream | Evidence now available | Defensible result |
| --- | --- | --- |
| The role is advertised | Exact operations unknown | Conditional assessment only |
| The selected offer supports whole buffered reads only | Required operation absent | Block the stream request |
| A second supplier supports the operation | Binding still restricted to the first | No change for this request |
| The second supplier is selected within the approved terms | Required bounds confirmed for the same use | Capability requirement met. Check current authority separately. |

**PR-06 · Comparison.** Make the changed premise intelligible. In the first two rows, learning more about the same supplier changes the assessment before any body is read. In the last two rows the binding changes. The same plan name and the same top-level status cannot settle either comparison.

## 4. Which finding controls a decision?

**PR-07 · Applicable finding.** Require the readiness, binding and permission to concern one actual use under [PH-01](05-Rights-at-the-time-of-use.md). A blocked mandatory operation prevents that use. A reduced service can be acceptable when it still satisfies every required term. A failed optional branch need not prevent another independently eligible one. If the branch remains undecided, preserve its condition.

**PR-08 · Next action.** The permitted reader can tell whether to supply a missing input, choose an eligible alternative, seek permission, wait for a fresh observation, reduce the requested scope explicitly or investigate an earlier effect. Distinguish an operation that can be tried from one that has succeeded. A favorable check cannot guarantee continuing availability.
