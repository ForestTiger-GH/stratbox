# LLD-SBX-A01-002700 · What was known at each origin

**An error becomes usable only after its outcome and the necessary calculation are available.** This proposed [origin decision](../../../02-What/01-Stratbox/01-Statistical-objects/50-Predictive-value-against-a-baseline.md#2-could-the-indicator-have-been-used) reconstructs [a series of feasible choices](../../../03-How/01-Stratbox/04-Integration-and-calculation/50-Comparing-predictions-with-a-feasible-baseline.md) without borrowing later knowledge.

[Direct dependencies](74-Origin-evidence-dependencies.md#lld-sbx-a01-002700) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m03) · [R03](#lld-sbx-a01-002700r03). Determines which decision opportunities can support the claimed comparison.
- Contributes [ARC-SBX-A01-000150#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000150m02) · [R01](#lld-sbx-a01-002700r01). Establishes the actual projection scope and any reserved outcomes.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R02](#lld-sbx-a01-002700r02). Supplies eligible input vintages at each decision.
- Contributes [ARC-SBX-A01-000300#M03](../../../04-Architecture/02-Forecast/04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000300m03) · [R02](#lld-sbx-a01-002700r02). Qualifies availability of prior errors where a Forecast selection is involved.

## Contents

1. Create the decision roster.
2. Recover the information set.
3. Decide which predictions qualify.
4. Delay an earlier error.

## 1. Create the decision roster

### LLD-SBX-A01-002700#I01

**FIXED.** The comparison owner keeps the scheduled decisions and their actual information history. The model owner produces an eligible prediction or a stated limitation. A later score on a frozen prediction can be computed without changing any earlier choice.

### LLD-SBX-A01-002700#R01

From the [approved comparison](71-LLD-SBX-A01-002690-Feasible-rival.md#lld-sbx-a01-002690r01) generate each origin, horizon and target with a common identity for all arms. Retain the relevant release, time convention, decision deadline, outcome and review cuts and any expected abstention. Preserve all origins during a training delay, holiday, missed run or interrupted operation under the agreed schedule. Identify each arm's own preparation and availability.

For every origin distinguish an actual decision supported by contemporary evidence, a historical simulation on an eligible information set, and a conditional exercise given future values. A simulated procedure may establish what information it could have used. It cannot certify actual on-time service without evidence of that act.

## 2. Recover the information set

### LLD-SBX-A01-002700#R02

Read allowed information as of the origin. For each required role establish publication, access, processing, revision and choice times using the [readiness test](../03-Period-and-unit-rules/135-LLD-SBX-A01-002470-Effective-lead.md#lld-sbx-a01-002470r02). Include transformations, fit windows, estimated seasonal effects, factor assumptions, eligibility thresholds and any parameter tuning. Keep an assumed future input separate from an observed value later occupying that period.

For learning from an earlier error require its actual prediction fixed, intended outcome issue eligible, the necessary support and scoring decision established, and the error available by the learning cutoff. Distinguish an initial score from one calculated under a later revision. Preserve a learning rule's input order. If contemporaneous ordering is unresolved, hold that historical choice or reconstruct only the separately authorized conservative alternative.

## 3. Decide which predictions qualify

### LLD-SBX-A01-002700#R03

For each eligible choice require the actual terms, then-available inputs and predicted target on the agreed basis. A projection conditional on an explicitly authorized scenario can be a planned decision if the scenario was chosen in time under that rule. A path using a later observed factor cannot be attributed to an earlier decision. Check that the designated result was usable by the named recipient and before the release when anticipating it.

Keep distinct timely output, permitted abstention, missing or late response, conflicting evidence, unresolved time and conditional-only result. A realized error requires later outcome matching. Record shared targets, overlapping training material and common base levels across horizons. Protect the agreed evaluation dates against tuning, including a change of fallback.

### LLD-SBX-A01-002700#R04

**BOUNDED_OPEN.** Reconstruct a finite sequence in chronological order or process independent positions with proof that no unavailable feedback can enter another decision. Preserve actual information frontiers when several decisions occur together. On restart recover frozen outputs, chosen inputs and earlier learning state. Bound retained histories and unresolved observations. A lost history cannot be reconstructed by applying today's final releases to every origin.

## 4. Delay an earlier error

### LLD-SBX-A01-002700#V01

An earlier prediction was 110. Its first outcome of 100 appeared on 4 March but the eligible score was available only on 6 March. An update on 5 March cannot learn from the error of ten. A revision to 108 on 9 March gives another score and cannot enter either earlier decision.

### LLD-SBX-A01-002700#V02

January X is first accessible on 20 March. A 5 March prediction relying on its actual value is conditional in retrospect. If a distinct assumption was frozen on 4 March, keep that assumption in the historical exercise even if it happened to equal the eventual reading.
