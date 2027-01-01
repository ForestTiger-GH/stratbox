# Charts and underlying tables

The reader can use a chart to locate a change and return to the exact observations supporting it. **A line through a date does not establish a measurement on that date.**

**Target definition CG-1.** Proposed Windows obligations for charts and their alternatives. The same requirements apply to the basic presentation and to a richer compatible renderer. No particular rendering component is required.

## Contents

1. Read the selected series.
2. Recognize a reduced view.
3. Check a trend or comparison.
4. Use an alternative presentation.

## 1. Read the series

**CG-01 · Selection.** A user can choose an eligible series and interval, inspect actual values in order and identify the plotted measure, source, geography, frequency, unit, scales and edition. The same selected observation in the chart and its table must have the same meaning. Identify the revisions and scenarios when actual values and forecasts appear together.

**CG-02 · Geometry.** Make the time spacing, scale changes, axis limits, additional axes, direction, baseline and transformation clear when they affect interpretation. Distinguish an interval represented by a band from a point estimate. Identify a discontinuity in coverage or definition before drawing a conclusion across it.

## 2. Reduced views

**CG-03 · What was drawn.** Identify filtering, grouping, interpolation and omission for display separately from absent, suppressed and inapplicable observations. If a reader points to an interval containing multiple observations, report that scope and allow permitted inspection of the members. A visual approximation must remain distinguishable from an exact value.

**CG-04 · Recoverable detail.** From a reduced view the user can reach the authorized underlying table or learn which detail is unavailable. Preserve the selected series and dates when switching. Changing window width must not silently change a calculation, its selected sample or the meaning of an exported number.

## 3. Trend and comparison

**CG-05 · Calculated overlays.** Where a fitted trend or comparison is offered, identify the model, sample, time basis, treatment of missing values, transformation, units and stated measure of fit. Distinguish a calculation on observations from one limited to displayed points. No inference of causation or forecast validity follows from fit alone.

**CG-06 · Claim limit.** Consider eight equally spaced dates. A small chart keeps the endpoints and both extremes at their original dates.

| Series | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 5 | 9 | 9 | 0 | 10 | 1 | 1 | 5 |
| B | 5 | 1 | 1 | 0 | 10 | 9 | 9 | 5 |

Both reduced views show 5, 0, 10 and 5. Both full sums are 40. A straight line fitted by least squares with an intercept to all eight values slopes down for A and up for B. A reader with only the four displayed values and the total must be told that the full trend remains unresolved.

## 4. Alternative presentation

**CG-07 · Equivalent reading.** Provide a way to inspect exact values, units, gaps and qualifications without relying on pointer hover, color or motion. If an optional renderer is unavailable, retain a usable table for supported numerical inspection. Describe any chart-specific comparison the available presentation cannot support.

**CG-08 · Copy.** A saved or shared chart identifies the question, selected editions, displayed interval and material reduction or missing context. Make clear whether the recipient can inspect the underlying data. A picture alone cannot confer access or establish every observation behind [the exported answer](12-Export-print-and-handover.md).
