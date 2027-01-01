# Scatter points and fitted lines

Two identical-looking points can represent returns over different intervals. A line through a two-dimensional plot can also describe a different model from the equation beside it. **Keep the plotted pair and the fitted relationship identifiable separately.**

**Target definition TG-1.** Proposed inspection of paired measures, including returns, with an optional linear overlay. Plotting is possible without fitting.

## Contents

1. Which observations form a point?
2. How can overlapping points be read?
3. What does the line represent?
4. What changes when the plot changes?

## 1. Which observations form a point?

**TG-01 · Pair.** Name X and Y, their units, transformations, actual [start and end positions](../04-Data-identity-and-reuse/25-Pairs-of-dates-and-return-intervals.md), lag and release basis. Support lookup of both original observations and adjustments for a return on each side. A Wednesday end alone cannot establish equal intervals if one market was closed Tuesday.

**TG-02 · Population.** Identify expected, eligible, drawn, filtered and fitted pairs. Preserve exclusions and their reasons. Displaying seven matching returns and a model fitted to eleven price levels requires distinct, explicit contexts. A level slope in currency per index point cannot be overlaid as a slope of percentage changes.

## 2. How can overlapping points be read?

**TG-03 · Multiplicity.** A location can contain several dates or groups. Expose all eligible identities or their authorised scope and provide a way to move among them without relying on pointer precision. An enlarged mark representing a count must disclose the grouping and cannot stand for a single observed amount.

**TG-04 · Hidden observations.** If the view samples, aggregates or hides positions, identify the rule, count and omissions and offer the [complete permitted pairs](../../04-Desktop/03-Result-and-draft-visibility/13-Reduced-lines-and-exact-lookup.md). A reduction suitable for a time line need not preserve a scatter distribution. Moving a marker to reveal overlap must not alter the value returned on inspection.

## 3. What does the line represent?

**TG-05 · Single predictor.** For a straight regression line identify the response, sole predictor, intercept convention, terms, units, actual sample and [fit measure](52-R-squared-and-the-reference-mean.md). Withhold unsupported uncertainty bands. Distinguish the observed predictor range from extrapolation. Connecting successive points in date order is a different representation.

**TG-06 · Several predictors.** For 10 + 2X + Z, holding Z at 1 gives 11 + 2X. Holding Z at −1 gives 9 + 2X. Neither line by itself shows all fitted values when Z varies. Offer [fitted versus observed amounts over time](62-Observed-fitted-and-conditional-traces.md) or an explicitly conditional slice with the fixed values and support identified. A fresh one-factor fit has its own sample and meaning.

## 4. What changes when the plot changes?

**TG-07 · Reading direction.** Swapping axes can preserve point membership while reversing the stated units. A new least-squares fit with the former predictor as response minimises different errors. Even a symmetric [correlation](46-Correlation-of-levels-changes-and-ranks.md) cannot justify taking the reciprocal of a fitted slope in general.

**TG-08 · Restriction.** Selecting points can identify dates for inspection. Distinguish an [explicit refit](../../04-Desktop/02-Interactive-operations/09-Chart-gestures-and-calculation-requests.md) on the selected set from highlighting or zooming. Disclose selection after viewing, influential exclusions and resulting limits on [interpretation](../05-Product-and-release-obligations/23-Quoting-a-statistical-relationship.md). Preserve the earlier fit when no new calculation was authorised.
