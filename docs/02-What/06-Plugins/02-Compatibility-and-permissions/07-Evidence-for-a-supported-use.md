# Evidence for a supported use

A replacement passes a check for corrected data, another for a stream and another for a restart. **The caller can ask whether it passed the corrected stream after a restart.** Even covering every pair of those conditions can leave this exact case open.

**Target definition PY-1.** Proposed duties when claiming support for a use under [PI-07 and PI-08](02-Versions-and-supported-combinations.md). No actual supplier, installation, benchmark or certification is assessed here.

## Contents

1. What does the claim cover?
2. Which evidence answers the question?
3. Which combination was missed?
4. What changes the verdict?

## 1. What does the claim cover?

**PY-01 · Defined use.** A caller and an extension author can identify the supported profile, participating releases, effective settings, execution environment, inputs, limits, operations, applicable failures and evidence promised to the consumer. Separate common requirements from those that apply only to an advertised capability. A declined optional capability gives no result about a different required operation.

**PY-02 · Evidence account.** State the expected cases independently of the observed successes. Identify which cases were examined, their conditions, time, responsible source, observations, limits and disposition. Preserve omitted, unavailable, interrupted, contradictory and inconclusive checks separately. A common grade cannot establish an unexamined requirement.

## 2. Which evidence answers the question?

**PY-03 · Strength.** Distinguish a declaration, a check with a substitute, direct evidence for the selected participant, a comparison in the delivered environment and observation of the requested use. These answer different questions. A repeated report of the same experiment supplies no additional independent trial. A missing resource, unsupported account or competing writer can invalidate a proposed transfer.

**PY-04 · Failure cases.** Require evidence appropriate to each advertised guarantee. A bounded read needs a case beyond its limit. An exclusive change needs a competing attempt. Recovery after interruption needs observations on both sides of commitment and after restart. A report of final contents alone cannot settle [PD-06](../01-Provider-capabilities/07-Delivering-one-or-several-members.md). Identify where an operational or specialist assessment remains necessary.

## 3. Which combination was missed?

**PY-05 · Coverage.** Suppose the first three months and the first six months are comparable cumulative totals. A changes from 100 and 260 to 130 and 260 on a corrected basis. B stays at 90 and 240. The required quarterly difference A less B changes from +10 to −20. Consider these hypothetical checks.

| Issue | Input | Session | Expected | Observed |
| --- | --- | --- | ---: | ---: |
| Original | File | Fresh | +10 | +10 |
| Original | Stream | Restarted | +10 | +10 |
| Corrected | File | Restarted | −20 | −20 |
| Corrected | Stream | Fresh | −20 | −20 |

Every pair of columns among the first three contains all four pairs of values. The corrected stream after restart is missing. A supplier using the old March basis only in that case would return +10 there. It would pass all four listed checks. The user must be able to identify that gap. The correction itself requires the comparable basis in [QI-03](../../01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md).

**PY-06 · Inference.** A claim extending beyond the observed cases needs a reason why the unobserved interactions cannot defeat it under the stated assumptions. Otherwise limit the claim to its established scope. One contrary eligible case defeats an unrestricted claim. A failure from an inapplicable configuration needs separate disposition.

## 4. What changes the verdict?

**PY-07 · Reassessment.** A changed package, resource, setting, participant, contract, policy, environment or failure model reopens the claims depending on it. Identify what can still be used, what needs new evidence and what is withdrawn. A new favorable assessment cannot change a previous failed or uncertain occurrence.

**PY-08 · Reliance.** A caller can distinguish supported use, support within an explicit limitation, a known unmet requirement and an open question. Preserve material limitations in a short view and make the underlying permitted evidence accessible. A claim of general support leaves [current readiness](04-Determining-readiness.md), [authority](05-Rights-at-the-time-of-use.md) and the evidence of the individual effect separate.
