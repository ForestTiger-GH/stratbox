# Qualifying a source table

A correctly opened workbook can put the wrong amount under a familiar heading. A failed download can leave an earlier supplied table usable for an explicitly limited question. The analyst needs a verdict on the particular source, observation and use.

**Target definition SQ-1.** These proposed Stratbox obligations apply to supplied, retained and newly acquired material in the [statistical source families under PC-04](01-Publishers-and-source-capabilities.md). They define the source evidence needed for numerical use. Each economic method has additional conditions.

## Contents

1. Establish which material can answer the request.
2. Identify what the publisher actually reported.
3. Judge coverage and missing observations.
4. Decide what can still be used after a change.
5. Test a later correction against the original question.

## 1. Which material answers the request

**SQ-01 · Chosen input.** Identify the requested source and issue, accepted entrance, delivery or encounter and the material used. Respect an explicit choice of supplied or retained input. Missing, unreadable or inaccessible material must be reported within the caller's rights. Choosing another publisher, revised issue, live acquisition or substitute estimate requires permission for that change. Even identical bytes do not establish another encounter. Apply [IS-01 and IS-02](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md) to competing occurrences and [OG-04](02-Publication-calendars-and-observation-gaps.md#2-which-clock-governs-the-claim) to the encounter.

**SQ-02 · Required parts.** Establish the required assets, tables, annexes, notes and controls for the requested use. Distinguish equivalent alternatives, components needed together and independent results. A substitute representation must preserve every relevant distinction. Two incomplete alternatives cannot automatically be combined into an edition. A missing required note can defeat one interpretation without preventing an authorized copy of the material.

A caller can supply a previously checked table. The user must be able to tell which earlier findings remain applicable and which still require evidence. Apply [SP-03 through SP-08](../04-Data-identity-and-reuse/01-Statistical-positions-and-permitted-routes.md) to an omitted step, a separate requested copy or a requirement to use the retained material itself.

## 2. What the publisher reported

**SQ-03 · Supported reading.** The analyst can establish the applicable source layout, table role, heading hierarchy, period, row and column identity and relevant notes for a reading. Distinguish recognition of a filename, format or grid from evidence for the selected coordinate. A row can move with its meaning intact. A familiar address can acquire another meaning. An ambiguous duplicate, unaccounted heading or unsupported revision must leave the affected interpretation unresolved.

**SQ-04 · Interpretation and scope.** Identify what the reported entry measures, the source population and exclusions, basis, period convention, applicable units, precision and treatment of signs. Preserve the relevant source tokens and qualifications or a checkable route to them for the agreed use. Distinguish publisher values from local estimates, corrections, transcription and calculation. A change to a footnote, classification, formula basis or reference mapping can require a new assessment even when the displayed figure stays the same.

For example, one bulletin reports 12 thousand new contracts in May. A later one labels the same row “through May” in a note. With a confirmed January origin and 9 thousand through April on the same basis, the implied May increment is 3 thousand. Without an applicable prior close or a directly reported May figure, the monthly value is unresolved. A justified cumulative quotation can still stand.

## 3. What is missing

**SQ-05 · Joint coverage.** Compare observed positions against the expected combinations required for this use. The expected set must have grounds independent of the surviving observations. Preserve valid exclusions and unknown coverage. An analyst can distinguish a complete requested slice, an incomplete result, conflicting duplicates, a failed check and a claim whose expected membership cannot be established. A check over the whole source remains necessary wherever it controls that slice.

| Required district | April | May |
| --- | ---: | ---: |
| North | 12 | Missing |
| South | Missing | 15 |

Both districts and both months appear. Only two of four required combinations have amounts. A separate request for North in April may succeed if the missing entries cannot affect it and all its own checks pass. A request for the change in either district remains unanswered.

**SQ-06 · Missing value or missing evidence.** For a present position preserve the publisher's supported distinction between a reported zero, suppressed amount, inapplicable item, blank of unknown meaning and failed reading. Keep a missing position, an omitted release and a lost right to inspect separate. No cause implies another. Apply [CR-02 and CR-03](../04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md) to the value and any permitted explanation. Withhold an otherwise useful total, comparison or diagnostic when it would disclose a protected cell.

## 4. Which use survives

**SQ-07 · Qualification boundary.** For every requested use identify the supported result and its extent, conditions, failed or outstanding controls and consequences for downstream work. Show which independent uses remain possible. When a full result was required, a narrower answer must remain labelled as such and may be offered only within the agreed terms. A control on every source member can prevent even a narrower result. Neither an available method nor a past acceptance of a similar file discharges the check.

A reported value can be suitable for quotation and unsuitable for comparison across a break. [CR-05 through CR-08](../04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md) govern useful harmonisation and evidence after extraction. [AR-05 through AR-07](../03-Operation-contracts/01-Analytical-requests-and-result-scope.md) govern completion and custody. A full integrated edition has its own [UE-01 through UE-03](../04-Data-identity-and-reuse/03-Harmonised-Universe-editions.md) obligations.

**SQ-08 · Changed basis.** When a qualifying premise changes, identify the affected uses and what evidence can still support each one. Distinguish changes in physical layout, source definition, reported amount, qualification rule and applicable edition. Keep the old finding attributable within its original conditions. A new interpretation must show its own basis. Apply [IS-06 through IS-08](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md) to the reach of the review and the right to replace an issued result. A new alert alone settles none of these decisions.

## 5. The same quarterly request

A reader has a first-quarter cumulative amount of 100 and a half-year amount of 260. Assume exact additive flows from the same January start, comparable coverage and all conditions of [QI-01 through QI-08](../01-Statistical-objects/01-Quarterly-increment.md). The second quarter is 160. The reader retains the original quotation.

| New evidence | Permitted conclusion |
| --- | --- |
| The row moved, with a confirmed mapping and unchanged meaning and amount | The same calculation can still yield 160 on the verified reading. |
| A later qualifying half-year report replaces 260 with 270 | A renewed selection using that report gives 170. The first quotation still identifies 160. |
| The new 270 includes a previously excluded population | The new half-year figure can be quoted in its own scope. The difference cannot establish the requested flow without compatible inputs. |
| The 270 covers only part of the last day or denotes a closing stock | The required interval or quantity kind fails even if the arithmetic is exact. |
| The March comparison is unavailable | The subtraction lacks a required input. Neither an assumed zero nor a later headline fills it. |

An earlier forecast using the original result retains its chosen input under [FC-03](../../02-Forecast/01-Documents-and-scenarios/01-Forecast-ownership-and-independent-use.md). A later evaluation can select a different eligible issue.
