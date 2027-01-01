# Bank statement formulas

A correct sum can answer the wrong question. In the corporate funds definition, account 408 already contributes through accounts including escrow. The separately displayed escrow amount cannot be added again.

**Target definition BM-1.** This proposed Stratbox reference set identifies 22 reproducible results on Bank of Russia forms 101, 102 and 123. A label below names a specific calculation on a qualified report. Use as an official economic aggregate or a comparison with another source requires separate evidence. For direct readings and field adjustments use [reported form indicators](07-Reported-form-indicators-and-adjustments.md).

## Contents

1. Read the formula notation and choose the basis.
2. Select a closing stock on form 101.
3. Identify the period and sign for form 102.
4. Calculate form 123 capital measures.
5. Explain gaps, overlapping terms and changes of definition.

## 1. One basis

**BM-01 · Definition and operands.** The analyst can select a named result below on the applicable layout for one bank, reporting date, source edition and period under [BF-01 through BF-07](../02-Publisher-coverage/08-Reporting-forms-and-registered-subjects.md). These tables fix the proposed BM-1 reference edition. Confirm the form, field meaning, actual measurement date or interval, perimeter, unit and account-plan correspondence in force on that issue. A changed layout requires a supported binding before reuse. No date alone establishes applicability.

Each token in an expression denotes the **amount at that source code**. A dot belongs to the code. A leading minus sign negates one amount. The answer is the exact sum of the signed reported amounts in thousands of rubles. Keep finite decimal precision without intermediate rounding. A display conversion needs its own unit and stated rounding. The result remains conditional on the precision of the operands.

## 2. Form 101

**BM-02 · Eleven balance definitions.** Use only the chapter A closing total and the specified side for every term in a row under [AB-01 through AB-07](../02-Publisher-coverage/09-Account-chapters-and-reporting-windows.md). Side 1 denotes assets and side 2 liabilities. The monetary stock belongs to the reporting date. Dots and terminal zeros such as those in 45.0 are significant.

| Measure | Side | Required amounts |
| --- | ---: | --- |
| Loans to individuals | 1 | `45.2` |
| Loans to companies | 1 | `441 + 442 + 443 + 444 + 445 + 446 + 447 + 448 + 449 + 450 + 451 + 453 + 454 + 460 + 461 + 462 + 463 + 464 + 465 + 466 + 467 + 468 + 469 + 470 + 472 + 47.1 + 45.0` |
| Household funds | 2 | `42.2 + 522` |
| Corporate funds | 2 | `401 + 402 + 403 + 404 + 410 + 411 + 412 + 413 + 427 + 428 + 429 + 430 + 405 + 406 + 407 + 408 + 414 + 415 + 416 + 417 + 418 + 419 + 420 + 421 + 422 + 425 + 431 + 432 + 433 + 434 + 435 + 436 + 437 + 439 + 476 + 521 + 524 + 43.1` |
| Government funds within corporate funds | 2 | `401 + 402 + 403 + 404 + 410 + 411 + 412 + 413 + 427 + 428 + 429 + 430` |
| Corporate accounts including escrow | 2 | `405 + 406 + 407 + 408` |
| Corporate deposits | 2 | `414 + 415 + 416 + 417 + 418 + 419 + 420 + 421 + 422 + 425 + 431 + 432 + 433 + 434 + 435 + 436 + 437 + 439 + 476 + 521 + 524 + 43.1` |
| Securities | 1 | `501 + 502 + 503 + 504 + 505 + 506 + 507 + 512 + 513 + 514 + 515 + 516 + 517 + 518 + 519` |
| Escrow | 2 | `408` |
| Central bank loans before revaluation | 2 | `312 + 329 + 317` |
| Central bank deposits and interbank loans | 1 | `32.1 + 32.2 + 324 + 325` |

**BM-03 · Portfolio overlap.** The corporate funds expression uses the twelve government, four account and twenty-two deposit terms exactly once each. If every required term is one, the result is 38. The escrow term is already inside the four. The decomposition cannot support 39 by adding that separate line. A comparison with a [published client funds balance under LF-08](../02-Publisher-coverage/06-Bank-of-Russia-lending-and-funding.md) needs compatible population, exclusions, source basis and valuation.

## 3. Form 102

**BM-04 · Eight income definitions.** Use the supported statement total for the actual year-to-date interval under [BF-03](../02-Publisher-coverage/08-Reporting-forms-and-registered-subjects.md). For numeric codes in this reading preserve their five-place identity, including leading zeros. Preserve source signs even when subtracting an amount. For example, an expense field of 12 gives −12 under the operating expenses expression. A reported net fee of −19 stays −19.

| Measure | Required amounts |
| --- | --- |
| Net interest income | `11000 + 12000 + 13000 − 31000 − 32000 − 33000 − 34000 − 35000 − 36000 − 44000 + 14000 + 16000 + 24000` |
| Net fee income | `27000` |
| Other income | `22000 + 23000 + 24000 + 25000 + 26000 + 28050 + 29000 − 42000 − 43000 − 45000 − 46000 − 47050` |
| Operating expenses | `− 48000` |
| Reserves | `15000 + 17000 + 21000 − 37000 − 38000 − 41000` |
| Profit before tax | `01000 − 02000` |
| Taxes | `03000 − 04000` |
| Net profit | `61101 − 61102` |

The net interest and other income formulas each include 24000 positively. If only that field is one and all remaining required fields are reported zero, both results are one. These definitions support separate results. They provide no basis for adding those two rows as mutually exclusive contributions to profit. Use the specified profit expression for the named model result. Any alternative treatment requires a distinct definition and evidence.

For an eligible income measure a reader can separately request a [signed quarterly increment under QI-03 and QI-04](01-Quarterly-increment.md). Establish additivity, the earlier subtotal and precision first. Never infer gross loan disbursements from this signed change.

## 4. Form 123

**BM-05 · Three capital definitions.** Use C3 at the reporting date with the identified C1 code. For this numeric-code layout equivalent integer representations can identify the same code. Preserve the observed token. A blank is not the code 000. Two equivalent spellings cannot silently provide two amounts for the same term.

| Measure | Required amounts |
| --- | --- |
| Total capital | `000` |
| Base capital | `102` |
| Main capital | `102 + 105` |

With 102 equal to 8 and 105 equal to 3, base capital is 8 and main capital 11. The two are nested. Total capital requires its own field, even when the available components give a plausible number.

## 5. Evidence and limits

**BM-06 · Complete expression.** Require one eligible observation per term on the chosen basis. A repeated variable, conflicting assignment or incompatible scope prevents a unique result. A missing, non-disclosed or unreadable term leaves the result without an amount. Identify the affected term and reason within the caller's rights. Preserve actual zeros. An independent expression may still succeed. A known restriction on disclosure applies also to differences between results and to diagnostics.

**BM-07 · Reproduction and change.** A returned result identifies the definition edition, selected observation for each signed term, qualifiers, unit, value or limitation, actual coverage and source evidence. Preserve the distinctions between a reported amount, a calculated indicator and a presentation. A later rule or corrected account requires review of every dependent expression even if its displayed number survives. Retain the former basis for a permitted quotation. See [IS-06 through IS-08](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md) for renewed use and [BW-05 through BW-08](../05-Product-and-release-obligations/01-Banking-form-workbooks.md) for the evidence behind a saved book.
