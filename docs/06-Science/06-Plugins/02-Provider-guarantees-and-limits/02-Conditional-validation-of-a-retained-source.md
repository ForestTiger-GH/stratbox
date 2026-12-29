# Conditional validation of a retained source

A provider reports that an earlier copy still qualifies for reuse. The analyst then discovers that the copy is gone. **The validation can be genuine and the requested calculation still impossible.** The reply may add information about a prior representation without delivering any of its contents.

This is a conditional model for comparing public provider guarantees. The examples describe possible agreements between a reader and a provider. Their applicability depends on the actual service and the required evidence.

## Contents

1. Distinguish the claim about a resource from the claim about a calculation.
2. Recover the exact basis of a conditional request.
3. Examine a successful response and three different failures.
4. Test all orders of disappearance and restoration.
5. Choose the evidence appropriate to a recheck.

## 1. What changed when the provider replied?

Imagine two editions, May and June. The local reader has a previously verified May table. The service validates that representation again on a day when a separate June issue might be available.

| Question | Evidence that could answer it | Gap left by the conditional reply alone |
| --- | --- | --- |
| Was May previously obtained? | A bound observation and evidence of the original contents. | Which historical copy the reader used. |
| Did the provider validate the chosen representation? | A response matched to an eligible conditional request under the relevant terms. | Whether the prior body is still available. |
| Were bytes transferred again? | A separate body-bearing response and evidence of the received contents. | A validation without a body has no fresh payload to inspect. |
| Was May the latest eligible release? | Evidence of release coverage, revision order, eligibility and access by the assessment cutoff. | Validation of May can coexist with a June release. |
| Which edition entered the calculation? | The actual input consumed, its identity and the applicable mapping and method. | Even a successful transfer can remain unused. |

A local copy can remain available through an outage. The outage may leave the current state at the provider unknown. A successful response about the prior copy can reduce that uncertainty within its scope. Neither observation establishes that a published number is economically correct.

## 2. Conditions for reuse

Consider a provider that accepts an observation request with a validator, such as a tag previously supplied for the selected representation. Under the assumed agreement a matching bodyless response allows the reader to rely on that prior representation for a specified use. The following distinctions can change the answer independently.

- **Resource.** Identify the source, issuer, publication family, issue, asset role and format. The same address can serve another issue. Equal bytes under a different issue need not have the same evidentiary role.
- **Representation.** Determine which variant the route selected, including relevant request fields, their absence and the scope of access. A missing language preference and a stated default can select different variants. If the provider cannot delimit the variation, the reader may lack grounds to reuse any particular copy.
- **Request.** A shorter timeout or lower transfer limit can change whether an attempt is admissible while leaving the variant unchanged. A supplied tag alone does not establish a verified earlier acquisition or permission to read now.
- **Prior body.** Establish the association between the earlier request, response, validator and available material. Verify the actual body at the relevant use. A matching filename, remembered size or surviving digest cannot replace lost contents.

A validator can have weaker semantics than byte equality. A service may regard differently packaged tables as interchangeable for a given use. Such a promise could support a comparison of values under a specified interpretation while leaving a demand for byte-identical reproduction unsatisfied. A provider change also requires evidence that the new provider recognizes the old binding. Matching text in two tag fields can occur in unrelated scopes.

## 3. Response and recovery

Suppose a provider uses a bodyless 304 response for a successful conditional check. Under one illustrative agreement the reader first verifies the prior acquisition, route, representation, access, size and validator. It then verifies the correspondence of the returned conditions and the retained body again. A successful check retains the identity of the old material and adds a new observation about validation. The time of that observation differs from the original transfer time.

Three failures expose different gaps.

1. **Unqualified reply.** The reply arrived for an unconditional request, used a different representation or failed the agreed validator comparison. The reply cannot justify this reuse even if the cached file opens.
2. **Lost material.** The reply matches, but the prior file disappeared or changed during the exchange. A later verified restoration can support a new read where the terms still permit it. The original response supplied none of those bytes.
3. **Changed evidence.** A separate full response supplies different bytes under the same tag. The new comparison establishes the difference. A changed variant, an intermediary and an unreliable tag remain possible explanations. Conversely, a new tag with equal bytes does not establish a statistical revision.

One possible recovery rule allows a single unconditional retry after an unusable bodyless reply. If it returns a complete body, credit the new observation to the retry. If it again returns no usable body, the requested fresh read remains unresolved. A different agreement could end immediately to protect a transfer budget or forbid any alternative route. Reporting a second attempt as an uninterrupted validation of the first copy would erase the distinction that matters for replay.

## 4. Local availability during the check

Take three ordered instants Q, S and U for request, response and intended use. The prior body starts present, disappears at d and returns unchanged at r, with d before r. Assume distinct instants, fixed authorization and fixed remote response terms. We are testing local presence only. A real request can take another branch when the body is missing at Q.

| Order | At request | At response | At use | Continuously present from request through use |
| --- | --- | --- | --- | --- |
| drQSU | Yes | Yes | Yes | Yes |
| dQrSU | No | Yes | Yes | No |
| dQSrU | No | No | Yes | No |
| dQSUr | No | No | No | No |
| QdrSU | Yes | Yes | Yes | No |
| QdSrU | Yes | No | Yes | No |
| QdSUr | Yes | No | No | No |
| QSdrU | Yes | Yes | Yes | No |
| QSdUr | Yes | Yes | No | No |
| QSUdr | Yes | Yes | Yes | Yes |

Choose two of five positions for d and r in that order. The remaining three are fixed, giving ten histories. Four show presence at every inspection. For those four the disappearance and return fit into one gap before, between or after inspections. Only the two outside gaps preserve continuity. Three favorable point checks therefore cannot establish continuous custody. Equally, a historical gap need not defeat a question that requires only verified matching contents at the time of use.

The order QSdUr matters when a reader wants to reproduce a reported forecast score. The source was present at request and response. Its later absence prevents a fresh read at U if no other eligible copy exists. The evidence that the earlier score was computed can survive. Restoration after U supplies a separate opportunity to check, subject to the applicable permission and revision.

## 5. The cost of stronger evidence

A conditional check can save transfer volume when reuse is permitted. It still costs a request, retention and verification of the old material. With one retry, an unsuccessful check followed by a full transfer can cost more time than obtaining the body immediately. Repeated validation of a known issue cannot discover an issue outside the route searched.

A comparison of a historical result with a current one may need two retained editions, the transformations actually applied and their interpretation. Rechecking an earlier digest against a restored copy can settle a content question at lower cost than retaining all intermediate calculations. It cannot certify which data were knowable by an earlier date. A demand for continuous custody calls for evidence throughout the interval, such as a qualified history of changes whose coverage includes all ways the copy can be lost. An observation only at the end cannot supply that history.

Reconsider the conclusion when the issue, service terms, audience, variant, retained contents, release coverage or requested comparison changes. A short status such as “unchanged” is useful only when the reader can tell which equality it asserts.

## Related articles

Compare [eligibility at the time of use](../01-Substitutability-and-trust/03-Eligibility-at-the-time-of-use.md), [replacement after an interrupted transfer](01-Replacement-after-an-interrupted-transfer.md) and [information available at a cutoff](../../01-Stratbox/02-Publication-and-vintage-evidence/01-Information-available-at-a-cutoff.md).
