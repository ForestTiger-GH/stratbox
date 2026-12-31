# What a reduced chart preserves

**The first point, last point, minimum, maximum and even the exact total can agree while the trend slopes have opposite signs.** A small chart can answer a question about range and still be insufficient for estimating a trend. The decisive issue is which observations reached the calculation.

The examples concern a reader inspecting a chart and passing a copy to someone else. The selection rule and numbers are hypothetical. They test what can be reconstructed after reduction, without assuming any particular charting tool.

## Contents

1. Identify the observations retained in a narrow display.
2. Construct rising, flat and falling series with the same picture.
3. Count all possible trend directions.
4. Choose two additional points to inspect.
5. Distinguish a hidden point, a missing observation and an absent role in a copy.

## 1. Four displayed points from eight dates

Suppose eight equally spaced dates occupy one narrow part of a chart. The display retains the first and last observations and the unique minimum and maximum, in time order. It drops the other points. An accompanying total covers all eight dates. The amounts are in millions.

| Date number | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Full series | 5 | a | b | 0 | 10 | c | d | 5 |
| Shown | 5 | — | — | 0 | 10 | — | — | 5 |

The total is 40. The four hidden amounts are integers from 1 to 9 and sum to 20. Every date has a measurement. The dashes here mean **omitted from this drawing**. A segment passing through a date supplies no measurement at that date.

If all the reader needs is the range, it is exactly 0 to 10. The endpoint change is zero and the mean of the full series is five. The question “Is the fitted trend positive?” asks something else.

## 2. Three equally faithful pictures

Fit a straight line with a constant to all eight amounts against time. The dates have mean 4.5 and sum of squared deviations 42. The slope is the sum of the amounts weighted by their dates' deviations from 4.5, divided by 42. Multiplying numerator and denominator by two gives

**slope = (10 − 5a − 3b + 3c + 5d) / 84.**

The two endpoints cancel. Date 5 contributes ten to the doubled numerator. Placing high amounts early or late changes the sign.

| Hidden amounts (a, b, c, d) | Doubled numerator | Slope in millions per step |
| --- | ---: | ---: |
| 9, 9, 1, 1 | −54 | −9/14 |
| 7, 3, 8, 2 | 0 | 0 |
| 1, 1, 9, 9 | 74 | 37/42 |

Fitting just the four displayed points at their original dates gives 5/25 = 0.2 in **every** case. A correct fit to those four points is a misleading substitute for the eight-date question. Joining the retained points by straight segments introduces still another assumption about the omitted values.

## 3. All compatible histories

There are 969 ways to split 20 into four positive integer parts before applying the upper limit. Choose three of the nineteen gaps between twenty unit marks. If one specified part is at least ten, remove nine from that part. The remaining positive parts sum to eleven and can be formed in 120 ways. Two parts cannot both reach ten because the other two must be positive. Removing four groups of 120 leaves **489** histories.

To check the signs, set s = a + b. For each s from 2 through 18, a ranges from the larger of 1 and s − 9 to the smaller of 9 and s − 1. Use the same rule with 20 − s for c. The values b = s − a and d = 20 − s − c then follow. The doubled numerator is 110 − 8s − 2a − 2c.

| s | Negative | Zero | Positive |
| --- | ---: | ---: | ---: |
| 2 through 9 | 0 | 0 | 204 |
| 10 | 6 | 4 | 71 |
| 11 | 21 | 7 | 36 |
| 12 | 39 | 4 | 6 |
| 13 through 18 | 91 | 0 | 0 |
| All | 157 | 15 | 317 |

For example, at s = 10 both a and c run from 1 to 9. The slope is zero when their sum is 15. There are four such pairs and six with a larger sum. The remaining 71 give positive slopes. These counts describe the ambiguity of the drawing under the stated constraints. They give no probabilities for an actual series.

## 4. The value of two more readings

A reader can recover only two additional amounts. Which pair helps? Consider all 81 possible ordered readings of two specified positions. Each can be completed because the other two must sum to an integer t between 2 and 18.

- After reading **dates 2 and 3**, the unknowns c and d have sum t = 20 − a − b. Their contribution is 3t + 2d.
- After reading **dates 3 and 6**, the unknowns a and d have sum t = 20 − b − c. Their contribution is −5t + 10d.

In both cases d ranges from max(1, t − 9) to min(9, t − 1). Add the known terms, including ten, to each endpoint contribution. If the two resulting numerators have the same strict sign, every completion has that sign. Equal endpoints of zero would establish a flat trend. A range including zero and a strict sign leaves the exact direction unresolved.

| Extra dates | Force a negative slope | Force a positive slope | Direction unresolved |
| --- | ---: | ---: | ---: |
| 2 and 3 | 24 | 42 | 15 |
| 3 and 6 | 0 | 12 | 69 |

For the first pair, values (4, 4) leave t = 12. The numerator becomes 14 + 2d, positive throughout. The same readings on dates 3 and 6 leave 10 − 60 + 10d, ranging from −20 to 40. The second pair can be less informative because it leaves two distant points free to exchange their amounts. The 81 possible readings represent different numbers of histories. The table counts readings, without treating them as equally likely.

For a trend alone, an independently supplied weighted sum over all eight positions would also suffice. For a different model or a revised window, the information needed can change.

## 5. A chart after copying

Consider a different monthly chart, copied after two outcomes have arrived. Three layers use the same vertical scale in millions. The fit ends in August. The conditional projection begins in September, using assumptions made in August.

| Month | Observed | Fitted on the historical months | Conditional projection |
| --- | ---: | ---: | ---: |
| August | 27 | 27 | Outside horizon |
| September | 26 | Outside fit | 29 |
| October | 25 | Outside fit | 31 |

Six values occupy nine possible positions. The two August marks coincide. A later reader can see just one point and lose the fact that the estimate matched the observation. The three unused positions belong outside their respective ranges. By contrast, a missing July measurement **inside** the historical window can interrupt a line and affect estimation. A hidden layer, a gap in expected data and an inapplicable position answer different questions.

Zooming can reveal retained observations. It cannot recover discarded numbers from an image. Hiding a layer can leave a calculation unchanged. Excluding its inputs and fitting again requires a fresh account of the dates. On a delayed response, check which selection and which version of the data produced it before combining it with the current chart.

For a copy, make the dates, scale, legend, gaps and status of any assumptions readable at the destination size. A pointer-only label disappears from a static image. A table available by keyboard can distinguish overlapping points and expose values that a thumbnail cannot carry. For a repeat calculation, check that the authorised table contains the actual selected observations at the needed precision. Verify percentage units separately. Storing 17.39 in a cell that multiplies by 100 for display yields 1,739%, whereas the fraction 0.1739 displays as 17.39%.

## Related reading

- [Changed selections and previews](01-Selection-and-preview-scope.md)
- [Values pasted with another scale](04-Interpreting-pasted-amounts.md)
- [The historical fit and the later outcomes](../../01-Stratbox/09-Time-series-analysis/03-Regression-fit-and-conditional-forecasts.md)
- [The same series in several charts](../../01-Stratbox/06-Release-and-receipt-evidence/08-Identifying-series-across-report-formats.md#2-can-two-strokes-work-throughout-the-report)
