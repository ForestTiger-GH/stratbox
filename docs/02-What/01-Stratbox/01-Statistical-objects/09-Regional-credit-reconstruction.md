# Regional credit reconstruction

A displayed six million can be a source observation, a forced rounded result or a choice among several possibilities. To quote a regional amount, the reader must know which claim survives, what precision it has and which assumptions support it.

**Target definition RC-1.** This proposed Stratbox contract defines SORS reconstruction of corporate debt on the [SV-01 through SV-08 source profile](../02-Publisher-coverage/11-SORS-credit-source-populations.md). Amounts are nonnegative stocks at one date in millions of roubles. The reference rounding rule is a stated analytical premise. Its applicability to the chosen inputs must be established.

## Contents

1. Identify a regional amount and its components.
2. Interpret a printed figure and a numerical bound.
3. Distinguish a joint implication from an inherited figure.
4. Read the proof, its strength and a correction.

## 1. Corporate stock

**RC-01 · Output population.** A target identifies one disjoint region, one two-digit OKVED2 class and one measure at the selected date. The primary population is corporate lending to the covered legal entities and individual entrepreneurs. Require all 85 × 88 pairs for full analytical coverage. At each pair distinguish four nonnegative amounts.

| Measure | Performing roubles | Overdue roubles | Performing foreign | Overdue foreign |
| --- | ---: | ---: | ---: | ---: |
| Debt in roubles | 1 | 1 | 0 | 0 |
| Debt in foreign currency and precious metals | 0 | 0 | 1 | 1 |
| Total debt | 1 | 1 | 1 | 1 |
| Overdue debt in roubles | 0 | 1 | 0 | 0 |
| Overdue debt in foreign currency and precious metals | 0 | 0 | 0 | 1 |
| Total overdue debt | 0 | 1 | 0 | 1 |

A one includes that component once. Both foreign columns include precious metals. Amounts in those columns are already expressed in the common monetary unit. Total debt already includes overdue debt. Adding overdue balances to it would double count them.

**RC-02 · Coupled portfolios.** At every region, class and component require the amount for individual entrepreneurs within small and medium enterprises to be at most the SME amount, itself at most the corporate amount. The three populations are nested. An entrepreneur lower bound can raise both larger lower bounds. A corporate upper bound can cap both smaller amounts. A matching number cannot transfer its source identity between populations.

The four components give 29,920 amounts per portfolio, or 89,760 across all three. The six measures give 44,880 positions per portfolio. Keep both auxiliary portfolios in the constraints even for a request about one corporate value. A changed definition of portfolio membership requires requalification.

## 2. Source precision and bounds

**RC-03 · Printed and underlying amounts.** Require one positive finite reporting step h for the reference selection. A nonnegative printed multiple p of that step represents underlying amounts from max(0, p − h/2) inclusive to p + h/2 exclusive. Round to the nearest multiple, taking an exact half-step upward. Record the step and rule. Do not infer either from the decimals displayed. A different stated rounding rule requires a separately qualified reading.

At step one, 5.5 and 6.4 both print 6. Exactly 6.5 prints 7. A printed zero allows 0.4. A proven point of 5.8 has a separate representative of 6. Keep the two values and the original source precision. A missing value supplies no rounding interval of its own.

For every bound record its unit, direction, applicable assumptions, certification and whether the endpoint can be attained. Distinguish an open end, an unbounded side and an unfinished inquiry. A numerical tolerance cannot remove a possible report. The narrow closed interval from 5.4999998 to 5.5000002 admits both 5 and 6. Rounding its midpoint cannot prove either unique. A positive point smaller than a tolerance is still positive.

## 3. What the constraints establish

**RC-04 · Common assignment.** Require at least one assignment satisfying all applicable source intervals, component sums, territorial and activity memberships, portfolio inequalities and accepted additional premises together. Every contributing region and class must belong to the exact support of its aggregate. A feasible value has one such witness. A forced print needs the same print for every assignment. An exact underlying point needs the same amount in every assignment. A valid outer range wholly inside one reporting interval can establish a print once existence is proved. A wide outer range alone does not demonstrate competing solutions.

An empty feasible set signals contradictory premises. An unresolved search supplies no verdict of impossibility. Preserve independently supported source facts during either outcome. A preferred assignment or a choice under extra premises cannot prove a strict figure. A changed or weakened premise invalidates conclusions that require it.

**RC-05 · Conditional inheritance.** When expressly requested, support a separate reading that follows one positive printed amount through a complete disjoint partition of the same quantity and scope. Require one child already known to have the matching positive print and all its siblings known to print zero. Preserve the parent, children, partition and qualifying evidence. An unknown child cannot inherit from the parent alone.

If two such partitions locate the same amount at one common cell, assigning the matching print to that cell is an additional premise. Require that unique intersection and check the whole assignment with its resulting interval. For example, both tables below have row totals 5.6 and 0.3 and column totals 5.6 and 0.3.

| Possibility | First row, A | First row, B | Second row, A | Second row, B |
| --- | ---: | ---: | ---: | ---: |
| First | 5.3 | 0.3 | 0.3 | 0 |
| Second | 5.6 | 0 | 0 | 0.3 |

The grand total 5.9, the first row and column all print 6. The second row and column print zero. The first cell can print 5 or 6. Adopting 6 at the intersection retains the second possibility and rules out the first. Its feasibility does not make it inevitable.

## 4. Strength of a quotation

**RC-06 · Assumptions.** Preserve the named method as well as the strength of the premises. Classify each result within the following reference scale. Larger numbers identify successively weaker grounds. They carry no probability of accuracy.

| Tier | Ground | Limit |
| --- | --- | --- |
| 0 | Observed figure or strict consequence | Keep an observed cell distinct from a derived point or print. |
| 1 | Source-preserving inheritance or its consequences | A localization supplies an extra premise. |
| 2 | Identification across the specified rounding optima | A nonoptimal feasible assignment can disagree. |
| 3 | Preference under a declared comparison | Preserve the rivals and gap that made it decisive. |
| 4 | Controlled joint selection | One acceptable choice can coexist with other answers. |

A conclusion inherits at least the weakest tier it used. For example, an inherited SME six and a strict corporate cap below 6.5 can establish a corporate six at step one, conditional on that inheritance. The national and regional controls can be strict while the result remains conditional. For [CW-01](10-Industry-correspondence-for-regional-credit.md) retain the mapping assumption separately. The [CE-01 through CE-07 criteria](11-Credit-estimates-and-competing-values.md) govern estimates. A historical grade of three can denote selection in a shorter scale. Require its edition and method before interpretation.

**RC-07 · Defensible record.** For the same value keep all proofs, their source and support references, the current basis and any displaced representative. A stronger independent proof can improve the claim. Repeating the same assumption cannot. A method ranking among proofs of the same strength has no power to weaken an assumption. Conflicting claimed implications on the same premises require investigation before reliance. Different possible choices need their distinct status and selection rationale.

**RC-08 · Changed basis.** Preserve the earlier answer and show which assumptions, expected set, assignments, bounds, precision claims and deliveries relied on a changed input. Require renewed qualification and joint confirmation before using affected results on the new basis. A stop before that point must leave its limitation visible under [RQ-05 through RQ-08](../03-Operation-contracts/02-Regional-credit-analysis-requests.md). For a received number, check [the table and the retained evidence under RT-01 through RT-05](../05-Product-and-release-obligations/03-Regional-credit-tables-and-evidence.md).
