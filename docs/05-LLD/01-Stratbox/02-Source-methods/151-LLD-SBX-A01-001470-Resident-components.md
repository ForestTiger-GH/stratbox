# LLD-SBX-A01-001470 · Resident counts and component evidence

**A blank rural cell can coexist with a usable total and with a separately derived rural zero.** This proposed [population decision](../../../02-What/01-Stratbox/01-Statistical-objects/17-Population-counts-means-and-estimates.md#1-six-quantities) keeps the answers distinct through [component reconciliation](../../../03-How/01-Stratbox/04-Integration-and-calculation/26-Reconciling-population-and-per-resident-measures.md) and export.

[Direct dependencies](152-Resident-components-dependencies.md#lld-sbx-a01-001470) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000090#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m02) · [R02](#lld-sbx-a01-001470r02). Establishes field fitness and stock contradictions on the selected population.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001470r01). Supplies the applicable annual revision.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-001470r02). Checks the compatible scope of the components.

## Contents

1. Establish the three native readings.
2. Resolve a contradiction before absence.
3. Check an annual mean at its stated precision.
4. Return only the supported uses.

## 1. Identify a particular triple

### LLD-SBX-A01-001470#I01

**FIXED.** The population interpreter owns field and balance status for the selected territory. A reported component keeps the evidence of its actual occurrence. No derived value can complete a test of reported fields.

### LLD-SBX-A01-001470#R01

For the [actual regional position or independent country control](145-LLD-SBX-A01-001440-Population-sources.md#lld-sbx-a01-001440r03) or [qualified local path](147-LLD-SBX-A01-001450-Municipal-paths.md#lld-sbx-a01-001450r02) bind issue, revision, channel, source table, row, role, applicable notes, reference population and perimeter. Within a row distinguish total T, urban U and rural R for the scope of permanent residents. Bind either a stock on 1 January or a reported regional mean for the preceding calendar year. Resolve each role at its own coordinates. Two identical values on different bases remain two observations.

Read exact source magnitude and unit, including a supported grouping convention and scale. Require a finite nonnegative integer in persons after exact conversion. Reject a percentage, unresolved grouping, fractional person, inferred sign or unproved precision. Keep failure distinct from no physical cell, explicit blank, dash and any coarser unknown on a detached reading. Retain the original token and position within rights. A reported zero is available. Preserve defective evidence without introducing a numeric operand.

## 2. Check the stock

### LLD-SBX-A01-001470#R02

For comparable exact stock components test all known inequalities first. Any known component above an available total contradicts the partition. With three readings calculate d = T − U − R in signed whole persons. Only zero balances. Otherwise keep the signed conflict. With a missing term and no known impossibility return incomplete, with the specific untested equality. An invalid field leaves a separate defect.

A complete regional row needs at least reported total and urban, with rural unavailability qualified. For a separately requested total require an eligible T, all applicable shared controls, no unresolved defect bearing on T and no demonstrated component contradiction. If the use requires a complete reported triple, require three actual readings and a passed balance. A failed triple can still be inspected as a publication. No search for a different issue merely to improve agreement.

## 3. Check a mean

### LLD-SBX-A01-001470#R03

Keep the printed d when available. Resolve the rounding function, step and reachable population domain of each number. For a reported value p invert that function at p and intersect with the admissible nonnegative domain. For nearest with positive step h the endpoints are p − h/2 and p + h/2. Include each endpoint exactly when forward rounding it gives p. Reject an empty preimage. Use exact rationals. A stated exact amount has a singleton preimage.

For independent continuous ranges form the sum of U and R by adding respective endpoints, including a finite end only when both contributing ends are attained. Intersect with T. A common endpoint counts only when included on both sides. Test known restrictions even with missing terms, using the full nonnegative domain for an unknown component solely to detect impossibility. Missing terms cannot establish a reported balance. Send shared restrictions to the [joint test](153-LLD-SBX-A01-001480-Population-controls.md#lld-sbx-a01-001480r03) before giving a joint answer. Unknown rounding leaves the possible explanation open even where the printed arithmetic is available.

## 4. Authorize the requested claim

### LLD-SBX-A01-001470#R04

**BOUNDED_OPEN.** Return a qualified individual field, a row, evidence of balance or a separately requested residual. For an absent R require compatible exact T and U, an exhaustive disjoint urban and rural definition, T ≥ U, authority to derive and disclose and no conflicting evidence. Return T − U with both operands and derived status. Never substitute it for R in a reported share, transfer or independent control. Rounded printed means alone cannot supply an exact residual.

Bound cells, text, integer and rational lengths and inspection effort. On interruption keep the confirmed field scope and mark outstanding tests. Reuse requires the same evidence, rule and edition. Only a separate authorized operation can retain or release a result.

### LLD-SBX-A01-001470#V01

At T = 12 and U = 12 a blank R leaves the check incomplete. Deriving zero keeps it incomplete. A reported zero balances. Increase U to 13 with R still absent and the total loses qualification for the regional contribution.

### LLD-SBX-A01-001470#V02

The triple 12, 7, 4 fails as a stock. As nearest-unit means it has a possible witness of 11.7, 7.3, 4.4. Under exact precision the same printed triple fails. Remove the rounding information and keep +1 without asserting compatibility.
