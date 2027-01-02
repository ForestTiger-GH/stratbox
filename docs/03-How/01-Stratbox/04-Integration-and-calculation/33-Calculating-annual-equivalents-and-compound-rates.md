# Calculating annual equivalents and compound rates

**Identify what is observed and what is repeated by assumption.** A quarterly rise of 2% is consistent with an annual equivalent of 8.243216%. The other three quarters remain unobserved on that evidence.

**Target Stratbox procedure.** For an analyst comparing levels or flows and reporting actual, scaled or equivalent rates.

## Contents

1. Classify the annual question.
2. Match the spacing of the observations.
3. Solve the compound rate.
4. Check precision and interpretation.

## 1. Which year and which quantity?

**A1 · Under [AY-01](../../../02-What/01-Stratbox/01-Statistical-objects/26-Annual-rates-and-compound-growth.md#1-which-annual-question-is-being-asked) separate a year total, [trailing twelve-month amount](32-Comparing-rolling-totals-and-means.md), change across twelve months and one calendar year against another.** To compare annual flows require two full amounts. For a level change a year apart two comparable closes with their qualifications can suffice.

For [AY-02](../../../02-What/01-Stratbox/01-Statistical-objects/26-Annual-rates-and-compound-growth.md#1-which-annual-question-is-being-asked) check that an eligible flow was measured over a regular period and has not already been scaled. Under uniform repetition multiply a monthly 100 million by twelve to give 1,200 million per year at that pace. Multiply a quarterly amount by four. Identify the measured period and convention. A closing stock supplies no turnover for this operation. The scaled amount gives no observed future total.

## 2. How far apart are the readings?

**A2 · For [AY-03](../../../02-What/01-Stratbox/01-Statistical-objects/26-Annual-rates-and-compound-growth.md#2-how-is-growth-annualised) require comparable positive levels and a positive horizon h in regular periods.** Establish m periods per year. Compute 100 × ((end / start)^(m / h) − 1) percent. For 100 to 102 one quarter apart the annual factor is 1.02⁴ = 1.08243216. Multiplying the quarterly percentage by four instead assumes simple addition.

Apply [AY-04](../../../02-What/01-Stratbox/01-Statistical-objects/26-Annual-rates-and-compound-growth.md#2-how-is-growth-annualised) to like flow windows. Adjacent quarterly totals have a quarter between ends. Two trailing quarters ending a month apart share two months. Their spacing is one month despite their three-month duration. Require explicit grounds for annualising this overlapping comparison and state them with the result.

## 3. How many years elapsed?

**A3 · For [AY-05](../../../02-What/01-Stratbox/01-Statistical-objects/26-Annual-rates-and-compound-growth.md#3-which-compound-rate-is-supported) count y positive years under the declared convention.** Use 100 × ((end / start)^(1 / y) − 1) percent per year. From the close of 2024 to the close of 2026 there are two intervals. For 100 to 121 solve for the positive factor whose square is 1.21. Report 10% per year.

Under [AY-06](../../../02-What/01-Stratbox/01-Statistical-objects/26-Annual-rates-and-compound-growth.md#3-which-compound-rate-is-supported) hold this calculation for a missing start, nonpositive endpoint, unspecified fraction of a year or break in comparability. From 100 to zero [ordinary growth](29-Calculating-movement-and-growth.md) of an eligible amount is still −100%. From 100 through 80 to 121 the endpoint rate stays 10% despite an intervening fall.

## 4. Which digits are supported?

**A4 · For [AY-08](../../../02-What/01-Stratbox/01-Statistical-objects/26-Annual-rates-and-compound-growth.md#4-what-evidence-must-travel-with-the-answer) preserve the ratio and exponent.** For a positive annual factor with a fractional power reduce the exponent to positive integers p/q. Compare a proposed positive boundary raised to q with the original ratio raised to p. This settles the side of a [rounding boundary](../08-Recipient-verification/13-Verifying-precision-and-rounding.md) without reusing a rounded root. For doubling over two years, 1.41415² is below two and 1.41425² above it. Report about 41.42%. Squaring 1.4142 gives only 1.99996164. If the required decision cannot be established within bounds, identify the unresolved precision.

Under [AY-07](../../../02-What/01-Stratbox/01-Statistical-objects/26-Annual-rates-and-compound-growth.md#4-what-evidence-must-travel-with-the-answer) retain operands, intervals, annual convention, exposure, currency, price and adjustment basis. Distinguish an annual rate already reported, a local equivalent and any separately authored assumption that the movement will continue.

**FIXED.** Retain the observed movement, spacing and original defining ratio through the final decision.

**BOUNDED_OPEN.** Apply an explicit annual convention or give the observed movement alone. Test overlapping windows, a zero endpoint and a non-integral power.
