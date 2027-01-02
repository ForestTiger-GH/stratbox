# LLD-SBX-A01-001930 · What balance changes say about gross flows

**A balance increase of twelve with five of revaluation leaves seven to explain.** This proposed [stock and flow decision](../../../02-What/01-Stratbox/01-Statistical-objects/35-Currency-translation-and-balance-movements.md#3-what-happened-to-the-loan-balance) determines [what gross activity the evidence identifies](../../../03-How/01-Stratbox/04-Integration-and-calculation/40-Reconciling-currency-and-balance-movements.md). The answer depends on the admitted signed roles and the evidence for each.

[Direct dependencies](82-Stock-flow-evidence-dependencies.md#lld-sbx-a01-001930) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R03](#lld-sbx-a01-001930r03). Establishes which further amounts can be inferred from signed movements.
- Contributes [ARC-SBX-A01-000060#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m01) · [R01](#lld-sbx-a01-001930r01). Determines actual lending flows and stocks on the applicable source basis.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001930r01). Resolves both stock boundaries and the measurement of the intervening activity.
- Contributes [ARC-SBX-A01-000040#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m04) · [R04](#lld-sbx-a01-001930r04). Identifies use of a changed adjustment or scope in an explanation.

## Contents

1. Establish the stock boundary.
2. Reconcile all signed movements.
3. Identify the possible gross flows.
4. Decide what can be asserted.

## 1. Match the stocks and event interval

### LLD-SBX-A01-001930#I01

**FIXED.** The contribution evaluator carries a balance change, a recognized adjustment, a remaining net amount and a supported gross flow as distinct objects. An accounting identity cannot give a calculated remainder the status of an observed transaction.

### LLD-SBX-A01-001930#R01

Freeze the opening B and closing C, effective instants, common perimeter, classification, accounting basis, accrued items, currency, valuation convention, issue, precision and information cutoff. Establish the intervening event interval with its actual inclusion rules. A new holding acquired by transfer can raise the closing balance without a new advance. Resolve each change in membership or retain the break.

For each declared movement bind event type, sign, economic scope, amount, unit, status, timing, controls and evidence. Use the [native lending role](../02-Source-methods/31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870r01) for gross advances and the applicable [period coverage](../02-Source-methods/01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r03) for a sum of monthly disbursements. Include an event once even if two reports carry it. A known zero needs support. An authorized simplified example can specify that certain roles are zero.

## 2. Reconcile the signed effects

### LLD-SBX-A01-001930#R02

Let A, R and W be nonnegative gross advances, repayments and write-offs under this convention. Let E, T, V and H be signed exchange effects, transfers, other valuation and other volume changes. Resolve reversals by their actual classification before taking totals. Calculate D = C − B and S = A − R − W + E + T + V + H in one exact unit. Preserve D − S as a [separate discrepancy](65-LLD-SBX-A01-001850-Amount-reconciliation.md#lld-sbx-a01-001850r03) on a complete roster.

For E require the specified accounting treatment. A [two-date currency allocation](79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920r03) gives an endpoint explanation. To use it as booked exchange movement require evidence that the exposure timing and event valuation agree with the reporting convention. Hold unsupported substitution. If only some terms are established, subtract just those signed effects from D and name every remaining role. That remainder is a constraint on those roles together.

## 3. Establish what is identified

### LLD-SBX-A01-001930#R03

For fixed D, E, T, V and H let K = D − E − T − V − H. If the identity is exact, A − R − W = K. For a known W every nonnegative R with R ≥ −K − W gives A = K + W + R. Thus the least possible A is max(0,K + W) and no finite greatest A follows from this identity and nonnegativity alone. For any feasible pair, adding the same positive amount to both A and R preserves every stated equality.

Intersect with actual bounds and [joint evidence](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) before asserting a narrower range. An unknown E in [e,f] contributes a remainder in [D − f,D − e] when the other adjustments are zero. Do not select extreme values independently when terms share evidence. An exact identity with all other terms established can determine an implied amount. Preserve that derivation and the evidence required for calling it actual issuance.

### LLD-SBX-A01-001930#R04

**BOUNDED_OPEN.** Return the signed reconciliation, a conditional estimate or the supported gross amount. For a gross lending claim require qualified issuance or separately authorized evidence establishing precisely that flow. For a behavioural explanation require additional evidence of transactions and actors. Reassess the [actual uses](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) upon any change in scope, composition, timing, rates, write-offs or controls. Preserve the earlier basis and remaining uncertainty.

Bound event reconciliation, precision and feasible cases. A finite search without a proof of exhausted possibilities cannot establish a global bound. A partial return identifies unexamined terms and the conclusions still dependent on them.

## 4. Challenge the interpretation

### LLD-SBX-A01-001930#V01

From 100 to 112 million with E = 5 and T = V = H = 0, the triples (A,R,W) = (7,0,0), (14,7,0), (97,90,0) and (20,10,3) all fit. The pure exchange explanation conflicts with the established five. None of the four triples follows uniquely.

### LLD-SBX-A01-001930#V02

Let E range from 3 to 7 with the same endpoints. The unassigned remainder runs from 5 to 9. With E = 5, W = 0 and a separately established R = 8, the exact simplified identity gives A = 15. Removing the repayment evidence reopens the entire family, including 15.
