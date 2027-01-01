# Independent package and supported combinations

An analyst moves Forecast to a separate checkout. The next reader must still be able to open the saved forecast and identify who owes an answer. **The move may change where the code lives. It must preserve the supported client entry and meaning of the work.**

**Target definition IK-1.** Proposed package boundary under [FC-01 and FC-07](../01-Documents-and-scenarios/01-Forecast-ownership-and-independent-use.md). These are target capabilities. Each actual release and combination needs its own support evidence.

## Contents

1. What must be independently usable?
2. Which combinations matter?
3. Which selection is effective?
4. Which results demonstrate compatibility?

## 1. What must be independently usable?

**IK-01 · Stable entry.** The target Python package starts at `stratbox/src/stratbox_forecast/` beside the statistical library. When extracted into its own project, for example `stratbox-forecast/src/stratbox_forecast/`, the public import remains `stratbox_forecast`. Supported callers can use the same operations on the same supported materials. A checkout name must not determine forecast identity.

**IK-02 · First useful work.** With only the independent package and its declared requirements, a direct caller can create or read a supported document, enter and compare values, apply local calculations and adjustments, inspect supplied history, prepare a review copy and draft a reply. This work requires no statistical collection, guided application, shared host, directory or external delivery provider.

## 2. Which combinations matter?

**IK-03 · Scope.** Establish the supported operations and conditional limits for each composition. A neutral provider here offers a public capability such as reading a permitted resource.

| Available parts | Independent work | Conditional work |
| --- | --- | --- |
| Statistical library | Direct analytical request such as [QI-01](../../01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md) | A forecast operation requires Forecast |
| Forecast | Document, local calculation and supplied review material | A new factual selection needs appropriate evidence |
| Both | Each independent use | A [factual link](../02-Facts-and-calculations/13-When-actuals-are-optional.md) needs compatible definitions and authority |
| Statistical library and provider | Direct calculation | Use of the offered capability depends on fit |
| Forecast and provider | Independent document work | Reading a protected copy through the service needs permission |
| All three | Both independent uses | Combined requests must satisfy all applicable terms |

**IK-04 · Failure isolation.** Absence or incompatibility of an optional capability limits the dependent operation. Preserve safe independent work. If an operation explicitly requires an unavailable service or definition, identify the missing requirement. A local substitute cannot be described as satisfying a stronger shared mandate.

## 3. Which selection is effective?

**IK-05 · Identity.** A user can determine which package and version actually served a session, relevant source or installation, its supported document editions and any selected services. Distinguish declared compatibility from the combination actually loaded. A moved folder visible in a running session cannot establish a changed selection there.

**IK-06 · Competition.** Two competing copies or incompatible resource sets require an unambiguous supported selection before the affected work. If the selection cannot be established, stop that use without altering the forecast. Do not mix definitions from one copy with operations from another. A new session must be able to establish its choice independently.

## 4. Which results demonstrate compatibility?

**IK-07 · Reopening.** For each claimed source, installed and separate-checkout combination, compare the supported operations and [transferred evidence](14-Moving-a-forecast-and-its-evidence.md) from a fresh reader without the author's profile. Identify conditional and unsupported combinations. Finding the import alone cannot establish that the reader can interpret a rule, reproduce a calculation or reopen an issued copy.

**IK-08 · Boundaries.** The forecast supplies the meaning of its document, calculations and decisions. A statistical selection, application session, service receipt and human grant each require their own evidence. The same obligations apply to a direct caller and an application asking for the same forecast result. A new installation cannot create a [shared authority](../03-Review-and-decision-rights/13-Offline-review-and-shared-decisions.md).
