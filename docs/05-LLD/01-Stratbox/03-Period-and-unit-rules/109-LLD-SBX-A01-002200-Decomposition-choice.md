# LLD-SBX-A01-002200 · Comparing X-11 and SEATS on a common basis

**A comparison of two seasonal methods begins with the history and treatment each one actually used.** This proposed [method comparison](../../../02-What/01-Stratbox/01-Statistical-objects/42-X-11-and-SEATS-estimates.md#1-what-is-shared) defines [the contrasting evidence for X-11 and SEATS](../../../03-How/01-Stratbox/04-Integration-and-calculation/44-Comparing-X-11-and-SEATS-estimates.md). It can identify a difference without establishing a unique preferred estimate.

[Direct dependencies](110-Decomposition-choice-dependencies.md#lld-sbx-a01-002200) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000130#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m01) · [R04](#lld-sbx-a01-002200r04). Determines the supported comparison between actual decomposition methods.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-002200r01). Establishes common measurement, input treatment and time roles.

## Contents

1. Establish the common basis.
2. Recover the actual X-11 treatment.
3. Recover the actual SEATS treatment.
4. Compare the supported movements.

## 1. Bind the controlled comparison

### LLD-SBX-A01-002200#I01

**FIXED.** The seasonal analysis owner determines the purpose and the evidence required from each candidate. A request label cannot substitute for the decomposition actually performed. A recurrent use needs a decision for that purpose.

### LLD-SBX-A01-002200#R01

Freeze both targets and compare their [series identities](97-LLD-SBX-A01-002140-Seasonal-roster.md#lld-sbx-a01-002140r01), histories, coverage, valuation, units, estimation spans, cutoff, source and calendar editions, prior adjustments and intended retained effects. Recover transformation, reference scale, regression variables, interventions and search, differentiation and ARIMA orders, coefficient restrictions, fitted sample, outlier terms and extension assumptions. Record settings requested, inherited and actually applied separately for each run. Include every material automatic choice.

For an eligible monthly flow use X-11 as an inspectable initial reference for investigation and seek a comparable SEATS alternative where available. Neither name grants automatic preference. If preliminary treatment changes as well, describe a joint comparison or obtain a supported common-treatment pair. Keep unavailable or inadmissible candidates and reasons visible.

## 2. Establish the X-11 evidence

### LLD-SBX-A01-002200#R02

Require the actual decomposition mode, seasonal and trend filters, effective spans, extreme-value treatment, iteration and endpoint choices, including asymmetric filters and any dependence on extensions. Identify preliminary and final component estimates separately by effective run and stage. Read the selected final level for the actual target only. A preliminary iteration with the expected number of rows cannot serve in its place.

For each required diagnostic retain the corresponding M or Q identity where applicable, actual statistic, definition, stage, scope, status, applicable interpretation and limitations. Distinguish unavailable from inapplicable. Require the [actual extension evidence](111-LLD-SBX-A01-002210-Component-identity.md#lld-sbx-a01-002210r01) and a qualified comparison of endpoint sensitivity. A convenient summary score cannot erase a contradictory component or missing required check.

## 3. Establish the SEATS evidence

### LLD-SBX-A01-002200#R03

Record the estimated preliminary model and the model actually decomposed. Compare orders, terms, parameters, constraints and any approximation or substitution. Require evidence for admissibility of the component allocation, signal extraction assumptions, actual components, effective sample and available uncertainty. Preserve the reason for a change and the authorization and evidence for the replacement.

Distinguish failure to estimate the preliminary model, a fitted model without an admissible decomposition, a substituted decomposition requiring review and a completed candidate on its own actual basis. No earlier success on one stage can settle the next. If an alternative model qualifies, use its actual name and terms in every subsequent comparison.

### LLD-SBX-A01-002200#R04

**BOUNDED_OPEN.** Compare qualified candidates, preserve labelled alternatives or restrict the answer to an independently supported use. Reconstruct the applicable components and compare [both levels and movement within each fit](95-LLD-SBX-A01-002130-Seasonal-transition.md#lld-sbx-a01-002130r02), support, residual evidence, uncertainty, warnings, diagnostic availability and revisions on matched spans. Identify changed decisions and the cost of revising them on the proposed use.

Require an explained choice under the prior criteria for recurrent reliance. Material unresolved differences can preclude a unique choice. Averaging the estimates introduces a new method with its own performance, assumptions and review. Bound candidates, histories, evidence and comparison effort. Keep interrupted or missing results separate from a conclusion that no effect was found.

## 4. Distinguish the outcomes

### LLD-SBX-A01-002200#V01

One method gives 100 then 99. A second gives 95 then 96. The first movement is −1%, the second +100/95%. The larger final amount belongs to the declining path. Comparing just 99 and 96 would miss the direction.

### LLD-SBX-A01-002200#V02

The selected models share a calendar and history. One also searches exceptional dates while the other holds a fixed event. Their difference cannot be assigned solely to decomposition. A successful preliminary fit followed by a failed decomposition still supplies no final adjusted level.
