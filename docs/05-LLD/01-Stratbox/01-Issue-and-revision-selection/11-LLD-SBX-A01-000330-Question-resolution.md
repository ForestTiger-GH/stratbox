# LLD-SBX-A01-000330 · Meaning of a compound question

**Resolve each requested quantity under all the restrictions that apply to it.** “Amounts and numbers of loans issued to companies only” requires two answers. A company lending balance and a count covering all borrowers satisfy neither pair of requirements.

This proposed catalogue decision implements the [terminology rules](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/29-Names-translations-and-qualifiers.md#1-which-words-were-matched), [intent contract](../../../02-What/01-Stratbox/03-Operation-contracts/32-Resolving-an-economic-question.md#1-what-has-the-analyst-already-specified) and [resolution procedure](../../../03-How/01-Stratbox/01-Discovery-and-preparation/12-Resolving-an-analytical-question.md). It can return a prepared interpretation or a precise open question to an interactive reader or a software caller.

[Direct dependencies](12-Question-resolution-dependencies.md#lld-sbx-a01-000330) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000230#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000230m01) · [R03](#lld-sbx-a01-000330r03). Binds economic restrictions to each requested object and preserves materially different interpretations.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-000330r03). Qualifies correspondence when terms propose different measures or scopes.
- Contributes [ARC-SBX-A01-000010#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000010m02) · [R04](#lld-sbx-a01-000330r04). Carries the confirmed interpretation into the effective question when an action is prepared.

## Contents

1. Preserve exact expressions and typed relationships.
2. Build the required economic positions.
3. Resolve choices without allowing a rank to change meaning.
4. Test language, exclusions and correction.

## 1. Compare words without changing the question

### LLD-SBX-A01-000330#I01

**FIXED.** The terminology owner maintains scoped assertions of equivalence. The analyst accepts a particular interpretation. The catalogue decides eligibility on that interpretation. The action owner rechecks authority and evidence at use.

### LLD-SBX-A01-000330#R01

Keep the original sequence of characters, language, identifiers, punctuation, accepted context and spans within the permitted inquiry. Mark a supplied identifier by its naming authority. Compare authoritative identifiers exactly, including case, zeros and separators, unless the issuing scheme defines its own comparison. An unknown scheme cannot authorize a spelling repair.

For ordinary words maintain separate matching keys. The selected language profile specifies case, spacing, inflection and optional equivalence of the two written forms of Russian e. Keep the profile edition, original span for every term and the sequence of changes. Preserve negation, meaningful prefixes, grouping, numbers, dates and units. Do not apply word transformations inside exact codes. A lost or ambiguous span requires the original expression to remain available for reconsideration.

### LLD-SBX-A01-000330#R02

Resolve each match to one of the following relationships. Retain all competing supported identities.

| Relationship | Permitted inference |
| --- | --- |
| Exact scoped identity | Identify the corresponding definition for its valid interval. |
| Reviewed equivalent or continuous rename | Use the same concept within the documented scope and dates. |
| Inflection, unreviewed translation, typo or private synonym | Offer a candidate and the changed text for review. |
| Broader, narrower, related, estimated or reconstructed | Explain the difference and require separate authorization for substitution. |
| Collision, split, merger or disputed mapping | Keep unresolved until a supported correspondence and choice exist. |

A maintained equivalence needs both expressions, languages, owner, authority, effective dates, domain, meaning, positive example and close counterexample. Verify evidence both ways before accepting equivalence. A single preferred translation cannot settle a mortgage versus housing-loan distinction. Keep personal synonyms within their owner scope. A proposed correction remains available alongside the original even with other results present.

## 2. Require the whole relation

### LLD-SBX-A01-000330#R03

For each action write one position per ordered object and role. Attach a qualifier to its actual span of influence. Represent a common restriction on two requested quantities on both positions. Keep the alternatives where the span itself is ambiguous. Classify each term as explicit, already accepted, suggested, absent or contradictory. A proposed default never overrides a restriction. Preserve every unmatched term.

Validate the dates and the accumulation interval first. Then intersect the source, effective definition, measure, entity, population, geography and role, period, frequency, observation kind, contract currency, reporting unit, classification, dimensions, adjustment and variant for each candidate on the same position. Require evidence for each necessary qualifier and compare the [actual input and control ranges](13-LLD-SBX-A01-000340-Common-method-coverage.md#lld-sbx-a01-000340r01). Reject a contradiction, keep an untested condition open and identify a specific ineligible neighbour separately. A published amount, model estimate and calculated sum carry distinct origins even at equal values.

## 3. Decide or clarify

### LLD-SBX-A01-000330#R04

Project each surviving interpretation to its protected tuple of actions, selected identities, roles, restrictions, support and effects. Merge only proven equivalents. A clear unmet requirement is a gap. For unresolved meaning, identify the first requested position with competing material interpretations, then the earliest contested qualifier in the question. Offer the supported alternatives and the consequence of each, including retaining the original question. Resolve a missing necessary term directly. Never ask the reader to choose between two known invalid options.

**BOUNDED_OPEN.** The provider can order visible suggestions under a disclosed ranking profile. A unique authorized interpretation requires sufficient search coverage, all obligations met and no material unsettled competitor, or a decisive selection under an explicitly accepted rule. Preserve an eligible partial answer only under the agreed terms. A choice prompted by an assistant has the same review requirements. Return the same missing decisions to an automated caller.

Before action compare the [actual choice with the review](../04-Plan-and-value-lifetime/17-LLD-SBX-A01-000240-Request-review.md#lld-sbx-a01-000240r03), including additional reads, cost, discretion, authority and changes after acceptance. Reopen affected positions on changed evidence. Keep an earlier accepted choice and any revised question separately. For t requirements and k candidate interpretations a direct check uses at most t × k comparisons plus lookup and coverage work. Bound phrase expansion and joint combinations. If interrupted retain the unexamined scope. Ranking a prefix cannot prove a unique answer.

## 4. Distinguishing checks

### LLD-SBX-A01-000330#V01

Ask for non-oil-and-gas revenue. A broader revenue total may remain visible as related. An oil-and-gas line fails the requested restriction even when it shares more words. Remove the prefix deliberately and require a new effective interpretation. Distinguish codes AB-01 and AB01 under an exact code scheme.

### LLD-SBX-A01-000330#V02

Ask for the amount and count issued in area A in Q2 of an accepted year. Supply a qualified flow and two count definitions, contracts and borrowers. Only the count remains ambiguous. Reorder the list and change language. Preserve that decision. Replace the quarter by an end date of 31 June and require correction before either selection. Remove the count from the original question and keep the amount's area and borrower restrictions.
