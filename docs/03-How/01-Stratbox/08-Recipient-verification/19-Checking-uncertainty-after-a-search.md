# Checking uncertainty after a search

**Ask which event would count as an error.** A procedure can detect a signal in a collection and still attach it to the wrong series or lag.

**Target Stratbox procedure.** For a reviewer distinguishing an observed statistic from an inferential claim under an explicit reference experiment.

## Contents

1. Define the event and repeatable choices.
2. Construct the reference.
3. Test the numerical boundary.
4. Count repeated opportunities.

## 1. Which result needs protection?

**A1 · For [XH-01](../../../02-What/01-Stratbox/01-Statistical-objects/49-Uncertainty-after-a-search.md#1-which-event-needs-a-probability) write down the population, statistic, tail, assumptions and decision.** Separate precision for one fixed pair, a test of no association, the chance of any false selection and the expected false share among discoveries. A fixed-pair interval does not cover the largest absolute statistic of a search by construction alone.

Under [XH-02](../../../02-What/01-Stratbox/01-Statistical-objects/49-Uncertainty-after-a-search.md#1-which-event-needs-a-probability) recover the [actual family](../01-Discovery-and-preparation/33-Searching-for-related-indicators.md), earlier trials, failures, exclusions, controls, windows, eligibility and tie rules. List fixed inputs and those to vary. If either sign could have won, compare absolute magnitudes even when the displayed sign is positive. A prior positive-only question permits a different tail.

## 2. What must a repeat preserve?

**A2 · For [XH-03](../../../02-What/01-Stratbox/01-Statistical-objects/49-Uncertainty-after-a-search.md#2-which-dependence-matters) evaluate a fixed pair on its [actual intervals](../03-Interpretation-and-alignment/29-Pairing-dates-and-return-intervals.md).** For a block-based interval specify the regime in which blocks can stand in for one another. Keep the two series together. Mark gaps, justify block length against persistence and overlapping windows, count the usable blocks and repeat at plausible lengths. A handful of effective blocks may support only a sensitivity description.

For [XH-04](../../../02-What/01-Stratbox/01-Statistical-objects/49-Uncertainty-after-a-search.md#2-which-dependence-matters) a test of a selected winner needs a reference under absence of the tested relation. Specify what dependence remains possible, including common factors, temporal persistence, missing data and relationships among peers. Generate each whole panel on those terms. Repeat the adaptive choices through selection with the same treatment of failed trials and no winner. Carrying observed pairs together can preserve the tested relation. Scrambling dates can remove persistence. If the null construction or the choice history fails review, return the descriptive comparison alone.

## 3. Which trial crosses the limit?

**A3 · Apply [XH-05](../../../02-What/01-Stratbox/01-Statistical-objects/49-Uncertainty-after-a-search.md#3-which-threshold-was-crossed) only under the agreed exchangeable comparison.** Suppose 999 reference maxima and the observation are exchangeable under the null. Count b reference maxima at least as large as the observed absolute maximum, including ties. Use (1 + b)/1,000. For a prespecified inclusive 0.05 boundary, 48 larger and one equal give 0.050. One more equal gives 0.051.

For [XH-06](../../../02-What/01-Stratbox/01-Statistical-objects/49-Uncertainty-after-a-search.md#3-which-threshold-was-crossed) retain trial generation and ordering, settings for reproduction, precision, count, ties and sensitivity to recalibration. With independent trials conditional on the observation and a tail probability near 0.05, the standard deviation of the simulated fraction is approximately √(0.05 × 0.95 / 999), about 0.0069. A grid spacing of 0.001 therefore gives little assurance of stability near the boundary. Report the panel decision, chosen peer, lag and sign separately.

## 4. What if we publish every month?

**A4 · Under [XH-07](../../../02-What/01-Stratbox/01-Statistical-objects/49-Uncertainty-after-a-search.md#4-what-changes-under-repeated-review) for R reported discoveries of which V are false, define the false share as V/R when R is positive and zero otherwise.** An expected-share guarantee requires valid inputs and an applicable multiple-testing rule with defended dependence assumptions. Report the family and procedure. Avoid assigning the bound to one quotation.

For [XH-08](../../../02-What/01-Stratbox/01-Statistical-objects/49-Uncertainty-after-a-search.md#4-what-changes-under-repeated-review) include every eligible look and rule for changing the family. For twelve independent chances of 0.05 the chance of any is 1 − 0.95¹², about 0.460. Identical events give 0.05 and disjoint events 0.60, the extremes with these marginals. Reassess monitoring and [fresh confirmation](20-Confirming-a-selected-relationship.md) whenever the rule changes.

**FIXED.** Reproduce the choices relevant to the claimed event or narrow the result.

**BOUNDED_OPEN.** An exact enumeration or qualified simulation may support a stated comparison. Test a boundary tie, dependence change and wrong attribution.
