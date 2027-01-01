# Pairs of dates and return intervals

A security and an index both have a Wednesday close. The security was closed on Tuesday. **The two latest returns ending on Wednesday can cover different intervals.** A comparison needs a decision about both ends.

**Target definition XC-1.** Proposed membership of a paired sample for a comparison, plot, correlation or fit. Identify all economic periods, release constraints and observations required on each side.

## Contents

1. What defines a pair?
2. Which start belongs to the return?
3. Which transformations preserve the question?
4. Which pairs reached the result?

## 1. What defines a pair?

**XC-01 · Expected positions.** Establish the target schedule and the intended relation to the second series before removing absent values. Identify both economic times, local time zones, actual closing instants, units, [selected editions](04-Issue-selection-and-historical-use.md) and applicable calendars. A later close on the same day can already contain information unavailable at the earlier close.

**XC-02 · Matching.** Require the [cardinality and basis](21-Matching-observations-across-sources.md) on each side. Distinguish an interval flow, an instant, a session change and a reporting label. Aggregate three full monthly amounts when a compatible quarterly flow is requested. Repeating one quarterly observation in three monthly positions cannot supply three independent measurements. A mixed-frequency study needs separate justification.

## 2. Which start belongs to the return?

**XC-03 · One session.** For a comparison of single-session returns require the same eligible start and end and one session on each side. Suppose the security closes at 100 on Monday and 104 on Wednesday. The index closes at 200, 202 and 206 on Monday through Wednesday. Wednesday's 4% security return and 100 × 4/202% index return do not make a matched single-session pair.

**XC-04 · Joint closes.** For returns between successive common scheduled closes, Monday to Wednesday instead gives 4% against 3%. Identify the elapsed time and intervening sessions. If both markets were open Tuesday and a record was lost, that is a gap under this schedule. A separate rule using successive observed common closes must show that it bridges the gap.

## 3. Which transformations preserve the question?

**XC-05 · Economic continuity.** Identify price, total return, denomination, distributions, changes of share count and adjustment edition. With a two-for-one split and no other event, 100 before and 52 after represent a 4% increase on the equivalent holding. A raw −48% price change has a different meaning. A later adjustment may be unavailable to a historical caller.

**XC-06 · Composition.** For simple returns expressed as fractions multiply consecutive gross factors. A gain of 10% followed by a loss of 10% gives 0.99 of the original level. For positive ratios, natural log returns add instead. Require matching conventions and actual intervals before comparing [the two transformations](../01-Statistical-objects/46-Correlation-of-levels-changes-and-ranks.md). No implicit bridge through an unavailable valuation.

## 4. Which pairs reached the result?

**XC-07 · Mask.** Keep expected pairs, their source positions, usable pairs, each exclusion and its reason, the common span, largest gap and any elapsed-duration weights. A missing interior close can remove two adjacent returns. Distinguish absence, invalid base, non-trading date, late observation and conflict within the permitted evidence.

**XC-08 · Comparison.** Separate each method's supported sample from the common sample used to compare methods. Retain the prehistory needed outside a visible range, including the first base and any [lagged observation](../01-Statistical-objects/48-Lead-lag-and-release-time.md). If a change of calendar, gap or cutoff changes the membership, identify the affected result before comparing coefficients.
