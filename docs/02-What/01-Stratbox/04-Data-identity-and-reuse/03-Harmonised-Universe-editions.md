# Harmonised Universe editions

An analyst can request three published monthly totals from an integrated edition, reopen that selection in a notebook and compare it with another reader's answer. Two sums of 30 can describe different observations. The analyst is entitled to know which selection each reader actually used and whether the same evidence supports both.

**Target definition UE-1.** Universe is the common statistical body of fully harmonised contributions. Its analytical meaning is independent of the chosen database. The following proposed obligations govern admission, use, substitution and availability to another reader. They specify no installed engine, storage format or benchmark.

## Contents

1. Decide what can enter the integrated body.
2. Establish the membership of one logical edition.
3. Judge an answer from a different engine.
4. Distinguish handover from a change of publication.
5. Recognize which results survive interruption.

## 1. Which contributions qualify

**UE-01 · Full harmonisation.** Every admitted contribution must have an established interpretation for its declared use. Require the exact origin, applicable measure and definition, entity, population, geography, dimensions, actual time coverage, value state, units, scale, precision, dated mappings and necessary controls. Preserve the relevant source evidence and treatment of each transformation. A parser can identify the source cell while the population is still unknown. Keep such a candidate outside the integrated body.

A fully understood state such as a declared suppression may account for a missing quantity under the edition's rules. It supplies no amount. A known limitation on precision must survive integration. Where precision is unknown, only uses explicitly allowing that state are eligible. The [earlier work on records, CR-05 and CR-06](02-Compact-records-and-detached-extracts.md#4-how-far-to-harmonise), may satisfy some requirements already.

**UE-02 · Origin and competition.** Distinguish source reports, calculations, estimates and explicitly selected forecast contributions. The last retain their forecast identity, authorial issue, scenario, horizon and basis. Integration requires separate authority and leaves the [independent forecast under FC-01 and FC-03](../../02-Forecast/01-Documents-and-scenarios/01-Forecast-ownership-and-independent-use.md) intact. An integrated forecast can never fill an observed-actuals requirement.

For competing contributions at one coordinate preserve their origin, relationship and the applicable rule for choosing, combining or excluding them. Two legitimate definitions may occupy distinct coordinates. A conflict over the same required fact must block an unqualified choice until settled. Arrival order or matching digits cannot settle precedence. A newly derived integrated result requires its own qualification and traceable operands.

## 2. What the edition covers

**UE-03 · Declared membership.** A logical edition identifies the exact admitted contributions and governing definitions, evidence, coverage and exclusions. Fix these for the life of that edition. A change to any of them requires a distinct edition even if every displayed number stays the same. Determine the expected population independently of returned rows, including required combinations of dimensions, interval boundaries, origin, allowed absence and multiplicity. Identify every missing, extra, duplicate, excluded or contested contribution at the permitted level. A required amount with no qualified value defeats a complete numerical edition for that scope.

A separately requested, narrower edition can qualify on its own merits. A failed annual edition cannot become a successful annual edition by dropping an incomplete month. A forecast and an actual can both be present in a comparison when the request declares both.

**UE-04 · Distinct copies and scopes.** The analyst must be able to distinguish the logical edition, its physical representation, the store holding that copy, the engine evaluating a request and the authority entitled to make it available. A verified repack can preserve the edition. An extract can preserve a selection while losing the rest. A claim to have reproduced particular bytes is stronger than an equivalent analytical reading in that respect.

Suppose four months have been admitted and the reader needs only the first three. A three-month extract can qualify if its relationship to the edition, necessary checks, dependencies and access remain established. A control on the April return can defeat even that selection if it governs the March figure. Without April the extract cannot establish a full copy in either case.

## 3. What the query must preserve

**UE-05 · Selection across engines.** For a supported query fix the requested edition, question, dimensions, coverage, operand roles, predicates, period rules, method, result order where significant, precision and evidence. A relative choice such as the latest eligible edition must identify its actual resolution. A caller can require a particular eligible engine or permit a choice among compatible readers. A required engine that cannot satisfy the terms leaves the request unsatisfied. An automatic choice must stay within the caller's grants, resource limits and evidence requirements and identify the reader used.

| Month | Published total | First component | Second component |
| --- | ---: | ---: | ---: |
| January | 10 | 6 | 4 |
| February | 12 | 7 | 5 |
| March | 8 | 3 | 5 |

Assume exact millions of one currency, three disjoint months and the same population. One reader selects the total each month. Another uses the two February components in place of its total. Both obtain 30. Only the first has answered a request for published totals. A request to verify all three decompositions requires the total and both components in each month. Summing all nine amounts gives 60 by counting the same activity twice.

**UE-06 · Numerical equivalence.** Compare complete typed identities and multiplicities, absence and conflict states, applicable evidence and qualifications before accepting equal numbers. Preserve the specified precision, conversion order, treatment of non-finite quantities, tie rule and rounding stage. Where exact division by two is requested, 5 and −5 must yield 2.5 and −2.5. Truncating to 2 and −2 preserves the zero sum while losing both results. A reader unable to handle an intermediate value or determine an applicable numerical rule must disclose the limitation and withhold the unsupported result. A result fitting in range after cancellation cannot justify an earlier overflow.

**UE-07 · Complete traversal.** A complete result must account for each expected occurrence exactly as specified through sorting, pagination, interruption and resumption. A first page containing A and B followed by B and D fails a four-member request for A, B, C and D. Equal display keys and the right row count cannot excuse the missing C. When the edition, visibility or continuation evidence changes, preserve any valid earlier part and identify the need for a new selection or a justified continuation. Never merge unchecked pages into a complete answer.

## 4. Who may make an edition available

**UE-08 · Reader and publisher.** An authorized notebook reader can select an edition and retain a permitted private answer without changing shared data. Permission to inquire, compute in place, export, hand over evidence and release a new shared edition can differ. The receiving analyst needs their own access. A compatible reader, an approved calculation or a copy in a new store carries no right to publish. For application use apply [EA-04](../../03-Engine/01-Execution-profiles/01-Application-work-and-host-authority.md#2-when-application-work-begins) and for an optional provider [PS-02 and PS-03](../../06-Plugins/01-Provider-capabilities/01-Optional-services-and-effect-evidence.md#2-the-selected-capability).

**UE-09 · Shared succession.** A named shared release must have a deciding authority, a defined audience and a distinct authorized transition from its expected prior state. A reader selecting a committed edition must obtain a coherent reading of that edition or a specific limit on access or availability. Two concurrent replacements depending on the same single prior state cannot both succeed as its next edition. A rejected or superseded attempt cannot silently replace the winner. An old citation remains attached to its selected edition.

## 5. After interruption

**UE-10 · Recovery and uncertainty.** A reader reopening a result must be able to distinguish an accepted edition, a candidate, a preserved answer, retained inputs and sufficient evidence to repeat a selection. Where the custody term has ended or evidence was lost, identify the resulting limit. For accepted hosted work the [continuation promise under EA-06](../../03-Engine/01-Execution-profiles/01-Application-work-and-host-authority.md#3-which-answer-survives) applies separately.

If a reply is lost during replacement of A by B, the requester needs a permitted inquiry into that exact decision. Seeing A later is consistent both with failure before commitment and with a completed switch to B followed by a return to A. Keep unresolved history explicit. Do not authorize another replacement solely from the visible name. A restored copy predating a withdrawal cannot reestablish permission. A [historical selection under IS-04](04-Issue-selection-and-historical-use.md) additionally needs evidence for the specified cutoff.
