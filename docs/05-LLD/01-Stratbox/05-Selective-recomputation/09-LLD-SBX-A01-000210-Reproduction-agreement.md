# LLD-SBX-A01-000210 · Agreement on a declared comparison

**Agreement belongs to the actual pair and the agreed rule.** Two candidates can each pass against a reference and fail against each other. A numerical pass can also leave a decision on opposite sides of its threshold.

This proposed decision applies the [comparison procedure](../../../03-How/01-Stratbox/08-Recipient-verification/09-Reporting-a-reproduction-check.md) to a stated reference and authorized trial. Keep the [degree of independence](07-LLD-SBX-A01-000200-Independent-repetition.md#lld-sbx-a01-000200r03) visible regardless of the measured difference.

[Direct dependencies](10-Reproduction-agreement-dependencies.md#lld-sbx-a01-000210) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000180#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000180m02) · [R03](#lld-sbx-a01-000210r03). Decides agreement against the specified candidate pair, precision and decision rule and reports untested scope.
- Contributes [ARC-SBX-A01-000180#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000180m01) · [R01](#lld-sbx-a01-000210r01). Fixes the protected comparison and required independence before results are examined.

## Contents

1. Recover the comparison population.
2. Apply the numerical contract to each pair.
3. Combine the findings and state the permitted use.
4. Challenge equality, tolerance and missing evidence.

## 1. Recover the comparison population

### LLD-SBX-A01-000210#I01

**FIXED.** The evaluation owner reports the property actually checked. A requester or other competent decision maker separately decides suitability. A trial cannot change an approved or published product. A report of agreement cannot establish fresh work that was never performed.

### LLD-SBX-A01-000210#R01

Freeze the required reference and candidate identities, ordered pairs, expected roles and positions, allowed substitutions, effective units, dispositions and comparison stage. Reconcile the actual attempts, acquisitions, evidence, common dependencies and permitted access. Compare role, typed member identity, multiplicity, meaning, qualification, value state and required order before numbers. Include missing, extra, disputed and ineligible members in the account. A known mismatch of required membership defeats full equivalence. Inaccessible evidence leaves the corresponding claim undecided.

Where a result involves a service, check the actual provider work, inputs, generation and shared dependencies. A second channel pointing to the same retained answer supplies no separate numerical performance. Keep the requested and achieved independence in separate fields from the actual comparison result.

## 2. Compare a position

### LLD-SBX-A01-000210#R02

For numeric positions require supported quantities in the same agreed unit and basis. Apply only authorized conversion or rounding at the specified stage and preserve the original difference before display rounding. Let r be the reference and c the candidate. Keep the signed difference d = c − r. For exact arithmetic use exact coefficients with aligned scales or rational cross-products. When a precise representation is itself required compare that representation too. A missing or withheld value is never a numerical zero. Compare explicit states under their own rule and withhold restricted details.

**BOUNDED_OPEN.** The requester can choose exact equality or an expressly permitted approximation before seeing the differences. For approximation require nonnegative finite absolute allowance a, relative fraction b where applicable, the reference quantity, zero policy, combination rule, direction, boundary inclusion, tie rule and rounding stage as applicable. Reject incomplete or contradictory terms. For a relative allowance on the absolute reference use b × |r|. Combine two applicable limits with the larger for either-test acceptance or smaller when both must pass. At r = 0 follow the declared policy, for example use only a. Never divide by zero. Under inclusion require |d| ≤ limit. Under exclusion require |d| < limit, including the case of a zero limit. Exact equality is a separate rule.

Keep the observed difference, applicable limit and conclusion. If exact equality meets the rule, record exact agreement. For a qualifying deviation record agreement under the specified allowance. Otherwise record disagreement. Non-finite or unsupported arithmetic gives a failed or undecidable check, unless disallowed representation itself is the named property being tested. Test any substantive decision separately on its own operands.

## 3. Combine the findings

### LLD-SBX-A01-000210#R03

For each required pair distinguish a demonstrated disagreement, a failed checking operation and a conclusion still open for lack of evidence. A demonstrated counterexample refutes universal agreement even if another check failed. With no counterexample and any unresolved or failed check, hold universal agreement. Affirm agreement only with established complete membership and successful evidence for every required case. For a verified empty population report no applicable pairs rather than a completed numerical challenge. A failed operation is not evidence that the figures differ.

For k candidates against one reference check k pairs. For all unordered pairs on n readings check n(n − 1)/2 where the rule is symmetric. When a reference-relative rule depends on direction, evaluate each prescribed direction separately, up to n(n − 1). Do not use a chain of approximate results to supply a missing pair. Bound both pair count and arithmetic width before expansion. At interruption retain individually confirmed comparisons and the unexamined remainder, with their actual terms and permission. Resume only on the same pair selection and rule.

### LLD-SBX-A01-000210#R04

Return reference, candidate, property, rule, actual extent, observations, exclusions, treatment, independence, unresolved conditions and permitted reliance. A detached finding must state which comparisons were completed and which require evidence the recipient does not possess. A verdict alone cannot support repetition. Recheck current permission and combined disclosure before release. If support expires preserve the narrower permitted record and identify the new gap. A correction or later tolerance rule creates another finding with its own basis.

## 4. Distinguishing checks

### LLD-SBX-A01-000210#V01

Use thousands, absolute allowance 1 and relative allowance 0.001 times the absolute reference. For reference 2000 and candidate 2002 the limits are 1 and 2. The larger inclusive rule accepts. Both-limits or a strict larger rule fails. For reference −2000 and candidate −2002 the magnitude test agrees but the signed difference reverses. For zero and candidate 1, an explicit absolute-only inclusive zero rule accepts.

### LLD-SBX-A01-000210#V02

Under a fixed inclusive allowance of one, the successive pairs 1000 to 1001 and 1001 to 1002 pass. The original to the last fails. Relative to 1000, both 999 and 1001 pass yet differ by two. A decision requiring a value strictly above 1000 differs between 1000 and 1001. Finally, compare (100, 100) to (102, 98) at exact precision. Equal totals survive two component discrepancies. Remove the second comparison. The first discrepancy still refutes complete agreement.
