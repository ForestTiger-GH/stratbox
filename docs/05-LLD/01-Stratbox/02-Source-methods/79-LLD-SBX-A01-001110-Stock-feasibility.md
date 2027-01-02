# LLD-SBX-A01-001110 · Common feasibility of regional stocks

**A possible balance needs a witness. An identified print also needs an exclusion.** This proposed [coupled stock model](../../../02-What/01-Stratbox/01-Statistical-objects/09-Regional-credit-reconstruction.md#1-corporate-stock) gives the [same evidentiary test](../../../03-How/01-Stratbox/04-Integration-and-calculation/18-Reconstructing-regional-corporate-credit.md) to a point, a print and a directional limit on a regional loan balance.

[Direct dependencies](80-Stock-feasibility-dependencies.md#lld-sbx-a01-001110) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m04) · [R04](#lld-sbx-a01-001110r04). Establishes possibility and exclusions on the exact coupled domain.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001110r01). Checks the component and currency correspondence across populations.
- Contributes [ARC-SBX-A01-000170#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m03) · [R03](#lld-sbx-a01-001110r03). Preserves the verified extent and stopping reason of a bounded proof.

## Contents

1. Construct the common domain.
2. Keep half-steps exact.
3. Check existence and exclusions.
4. Decide the precise claim.

## 1. Construct the common domain

### LLD-SBX-A01-001110#I01

**FIXED.** The regional credit interpreter owns admission of the mathematical answer. Every answer names its domain, units, direction, precision, supporting evidence and unfinished obligations. Numerical services can suggest a candidate. The interpreter checks the claim against the original restrictions.

### LLD-SBX-A01-001110#R01

For the [qualified stocks](75-LLD-SBX-A01-001090-Credit-supports.md#lld-sbx-a01-001090r04) cross each of the 85 basic regions with each of 88 classes and three portfolios. For each tuple use four nonnegative real balances in millions of rubles. Take the vector in order as performing rubles, overdue rubles, performing foreign and overdue foreign, including precious metals in the foreign category. This gives 29,920 variables per portfolio and 89,760 together. At the same region, class and component impose entrepreneur within SME ≤ SME ≤ corporate. These 59,840 adjacent comparisons keep both smaller populations active.

In coordinate order use the six linear forms below. For each observation sum its form over the exact member pairs of its [geographic and activity support](75-LLD-SBX-A01-001090-Credit-supports.md#lld-sbx-a01-001090r02). Attach all intervals for that quantity. Preserve the original aggregate and a separate residual of implied minus reported for every checked assignment. Never add nested populations.

| Measure | Coefficients in vector order |
| --- | --- |
| Ruble debt | 1, 1, 0, 0 |
| Foreign debt | 0, 0, 1, 1 |
| Total debt | 1, 1, 1, 1 |
| Overdue rubles | 0, 1, 0, 0 |
| Overdue foreign | 0, 0, 0, 1 |
| Total overdue | 0, 1, 0, 1 |

## 2. Attach reporting intervals

### LLD-SBX-A01-001110#R02

Retain finite decimal inputs as exact rationals. Require positive step h and a reported nonnegative integer multiple p. At nearest rounding with halves upward impose the lower limit max(0, p − h/2) inclusive and upper limit p + h/2 exclusive. A missing observation provides no interval and leaves its required use unmet. Store direction, rational endpoint and inclusion separately. At equal endpoints in an intersection require both inclusions. In a sum require every contributing endpoint to be attained for equality to be possible. Shared constraints can still prevent simultaneous attainment.

Keep a different reporting rule on a separately qualified basis. Never widen a bin to accommodate a solver tolerance. Derive a print of a known nonnegative value x by multiplying h by the integer floor of x/h + 1/2.

## 3. Check a single system

### LLD-SBX-A01-001110#R03

**BOUNDED_OPEN.** Check a proposed assignment by exact substitution in every equality, strict and closed inequality and extra premise, or use checked elimination. For a finite rational linear system replace equality with both weak directions. To eliminate a variable collect its lower and upper expressions after division, reversing the comparison on a negative divisor. Keep rows independent of the variable. Require every lower expression to be at most every upper, using strict comparison if either parent is strict. An absent side adds no pairs.

Track parent rows and factors. A false constant proved by these steps excludes all assignments. To establish existence finish elimination and back-substitute in reverse order. At equal extrema require inclusion. Between distinct finite extrema choose an interior rational, for a single finite side choose one unit inside, and for a free variable choose zero. Recheck the whole assignment. For a projection keep the target as the last variable with an equality to its linear form. An exact completed projection preserves endpoint inclusion. An unbounded direction requires proof of the whole open ray.

One elimination with l lower and u upper rows can add l × u comparisons. Check memory, coefficient lengths, steps and elapsed limits from the [accepted inquiry](77-LLD-SBX-A01-001100-Credit-inquiry.md#lld-sbx-a01-001100r02) before expansion. A bounded method can instead return a verifiable witness, an exclusion or one certified side. Record the checked extent and why work stopped. A failed search leaves the question open.

## 4. Decide the claim

### LLD-SBX-A01-001110#R04

First establish existence. A witness supports its value and print. For a claimed forced print p exclude both violations of its bin, below its lower boundary and at or above its upper boundary. A certified containing range inside the bin suffices. For an exact point exclude both strictly smaller and strictly larger values. Preserve the exact point separately from its representation. To establish ambiguity produce two assignments giving different answers at the requested precision. A loose bound spanning a boundary alone cannot prove ambiguity. A proved empty system reports conflict and supports no forced value.

### LLD-SBX-A01-001110#V01

At unit step the range [5.5, 6.5) forces six given existence. Include 6.5 and that proof fails. The two points 5.4999998 and 5.5000002 produce different prints. With a containing interval only, establish neither print. A positive 0.4 still prints zero.

### LLD-SBX-A01-001110#V02

Project constraints x ≥ 0, y ≥ 0, x + y = 6 and 0 ≤ y < 0.5. The result is 5.5 < x ≤ 6. Equality at 5.5 would require the prohibited y = 0.5. Witnesses 5.6 and 6 agree on the print and disagree on the point. Requiring x ≤ 5.5 makes the domain empty without changing the displayed total.
