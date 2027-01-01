# Conditional predictions and lagged inputs

At the end of August a model can estimate September from the August amount. For October it needs September's amount. **Replacing that missing observation with a prediction changes the procedure.** Waiting for the actual changes the information date.

**Target definition VM-1.** Proposed conditional values for a qualified fit and explicit factor path. The first offer stops at unresolved inputs. Separate examples show what a different offer would have to establish.

## Contents

1. What makes a date predictable?
2. Which values are conditional?
3. Where does a lagged model stop?
4. Which alternative is being compared?

## 1. What makes a date predictable?

**VM-01 · Basis.** Bind the equation, [estimation sample](../04-Data-identity-and-reuse/27-Observations-for-fit-prediction-and-score.md), full supported coefficients, units, future dates, information origin and [factor path](../03-Operation-contracts/29-Entering-a-future-factor-path.md). Require all terms for the particular output and a supported transformation back to its stated quantity. A missing future response does not itself block prediction.

**VM-02 · Scope.** Establish each date separately, preserving genuine dependencies. Distinguish an unavailable factor, unstable combination, unsupported model, absent review, withheld result and a valid number outside the historical range. A missing distant assumption need not prevent an independent nearer estimate.

## 2. Which values are conditional?

**VM-03 · Direct paths.** For the [activity example](51-Linear-equations-and-fitted-values.md) substitute September (9,1) and October (10,1) in X,Z order. The equation 10 + 2X gives 28 and 30 million. The equation 10 + 2X + Z gives 29 and 31. Both X values exceed the training maximum of eight. Show that extrapolation alongside the future numbers.

**VM-04 · Reference.** At the same August origin the last known amount of 27 provides a fixed reference for both months. A later update to 26 for predicting October belongs to a different information set. A supplied scenario that fails to occur can contribute to the observed miss. Do not assign the whole miss to the fitted coefficients without evidence.

## 3. Where does a lagged model stop?

**VM-05 · Lagged response.** With February through August responses in the same example, fit each to the preceding month's Y with a constant. Seven pairs give 11/18 + (97/90) × previous Y. With August at 27, September gives 1,337/45, about 29.7111 million. October needs September Y. Leave it unresolved in the initial calculation.

**VM-06 · Outside factor.** With a lag of one month of an external X, the October term instead needs September X. A value supplied by August as an explicit assumption can support that term. State the actual source period and availability. A September observation released later has a different status even if numerically identical.

## 4. Which alternative is being compared?

**VM-07 · Recursive alternative.** A procedure expressly allowing the first prediction as the next input would give about 32.6331 for October under VM-05. It needs a declared recursion, propagation of uncertainty and separate review. A freshly available actual September amount of 26 instead yields about 28.6333 at the new origin under the same equation. Keep the two paths distinct.

**VM-08 · Standing.** Identify conditional projections, later replays, historical fitted values, model extensions and [submitted forecasts](../../02-Forecast/01-Documents-and-scenarios/01-Forecast-ownership-and-independent-use.md) by role. A projection can receive a [score](58-Prediction-errors-and-loss.md) on its own evidence without entering an approval round. Its calculation conveys no authority to adopt or distribute a forecast.
