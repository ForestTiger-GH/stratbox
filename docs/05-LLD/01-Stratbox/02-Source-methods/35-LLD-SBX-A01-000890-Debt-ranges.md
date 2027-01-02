# LLD-SBX-A01-000890 · Overlapping external debt ranges

**Two identical debt amounts can answer incompatible maturity questions.** This proposed [selection decision](../../../02-What/01-Stratbox/02-Publisher-coverage/07-Rolling-statistical-tables.md#3-overlapping-debt-ranges) resolves [overlapping ranges](../../../03-How/01-Stratbox/02-Collection-and-decoding/09-Reconciling-rolling-statistical-tables.md) within one published series. It gives the caller the actual selected occurrence, surviving alternatives and the evidence still owed.

[Direct dependencies](36-Debt-ranges-dependencies.md#lld-sbx-a01-000890) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M05](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m05) · [R02](#lld-sbx-a01-000890r02). Resolves equivalent readings and the admissibility of each named selection.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R01](#lld-sbx-a01-000890r01). Preserves the actual hierarchy and period defining a position.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-000890r02). Verifies the stated bases for acting on equal readings.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R03](#lld-sbx-a01-000890r03). Establishes eligible editions on reopening.
- Contributes [ARC-SBX-A01-000180#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000180m02) · [R04](#lld-sbx-a01-000890r04). Reports shared evidence and the limits of independent comparison.

## Contents

1. Form the candidate set.
2. Resolve a representative or validate a named choice.
3. Reopen the evidence after change.
4. State what a second reading establishes.

## 1. Recover every relevant occurrence

### LLD-SBX-A01-000890#I01

**FIXED.** The rolling series interpreter owns comparison on the original hierarchy. The catalogue establishes eligible issues. A representative identifies a reading within the supported set. It cannot declare a release current, grant access, rewrite the parent series or admit a contribution to Universe.

### LLD-SBX-A01-000890#R01

Freeze the [required ranges](33-LLD-SBX-A01-000880-Monetary-observations.md#lld-sbx-a01-000880r01), actual eligible editions, question, inspection scope and intended use. Keep the range designation, source occurrence, sheet and row, published hierarchy in order, actual point or interval, period convention and native basis for each [candidate position](33-LLD-SBX-A01-000880-Monetary-observations.md#lld-sbx-a01-000880r02). Group by series, complete hierarchy and actual period before comparing values. A changed parent creates a distinct position pending explicit correspondence. A 1 January observation can close a preceding range only under the applicable documented rule. Preserve the actual day.

Reject a repeated presentation of the same original occurrence as a separate choice. Identify true alternatives by their occurrence evidence. Preserve the expected scope and every gap. An incomplete candidate enumeration cannot establish global agreement or a unique choice. A caller seeking an expressly named quotation can still receive a verified narrow observation within its limits.

## 2. Compare the alternatives

### LLD-SBX-A01-000890#R02

Compare status, value as reported, unit, scale, precision, original versus remaining maturity, adjustment, coverage and every effective note or control. A blank is distinct from a verified zero. An unreviewed note cannot be treated as agreement. Identical unresolved maturity can support repetition of the same native wording. It cannot establish the amount due within one year.

**BOUNDED_OPEN.** Where all relevant fields agree, use the disclosed representative order on the fixed candidate set. For the standard choice take earliest range start, then earliest range end, then the least established occurrence under a declared stable total order. If the necessary ordering evidence is missing, require a named choice. Preserve every alternative. This rule implies no recency or publisher precedence.

For a material difference preserve the conflict. Require an explicit selection of an actual candidate with grounds applying to this position, edition, purpose and use. Test any named choice even on an otherwise equivalent set. Match each instructed position and occurrence exactly once. Reject stale, extraneous, duplicated, absent or unused instructions. Check the chosen observation against the narrower requested claim. A valid selection can leave that claim unanswered.

For n occurrences a sorted grouping takes O(n log(n + 1)) comparisons. Compare each fully qualified signature to the first within each group. A missing comparison field holds equivalence open. Bound inspected bytes, effective notes, comparisons and surviving evidence. Stop with the untested extent if exhausted.

## 3. Preserve the decision

### LLD-SBX-A01-000890#R03

Return the selected original coordinate and value, governing hierarchy, period, qualification, alternatives, precise grounds and outstanding control status. Preserve source evidence and the selection separately. For a retained [subset](05-LLD-SBX-A01-000110-Compact-statistical-records.md#lld-sbx-a01-000110r04) trace the parent and rule in force. Recheck current inspection and return rights, the exact edition, surviving evidence and terms. A lost session cannot supply a missing row or an earlier entitlement.

If a new edition replaces the same year range, preserve the prior selection as originally qualified. On a request for the current series reassess [the new eligible set](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r04) and resolve R01–02 again. On a historical request with insufficient earlier material return the gap. A correction triggers [review of dependent uses](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02). Preserve the distinction between an altered observation and an amended selection rule.

### LLD-SBX-A01-000890#R04

For a claim of independent confirmation identify which original cells, definitions, periods, signs and calculations were actually checked again. Apply the [actual work test](../05-Selective-recomputation/07-LLD-SBX-A01-000200-Independent-repetition.md#lld-sbx-a01-000200r03). Report common interpretation, unavailable sources, shared intermediates, disagreement and cells still awaiting inspection. Return supported findings within their actual extent. A file export or different service can expose the same reading error. Require independent evidence for wider correspondence and a separate [harmonised target decision](../06-Edition-commit-and-recovery/01-LLD-SBX-A01-000150-Universe-admission.md#lld-sbx-a01-000150r02) for a proposed integrated contribution.

### LLD-SBX-A01-000890#V01

Three eligible ranges repeat 100 for one period and hierarchy. All say remaining maturity within one year. A supported representative suffices. Change the middle reading to original maturity within one year. The automatic choice fails even if the earliest range did not change. A named choice of the middle row permits the original-maturity quotation only. Change the middle parent instead. Reassess the candidate groups before applying any instruction.

### LLD-SBX-A01-000890#V02

The analyst retains only a later range after choosing the earlier one. A new copy with the earlier label now reports 104. An instruction pointing to the original 100 remains unfulfilled by either retained alternative. Two readers agreeing on 104 establish neither the earlier selection nor that they independently checked the original.
