# Conditions and repeated members

A reported zero can trigger a valid branch. A missing control cannot take its place. **The caller must be able to establish which decision applied to each occurrence, including work that never started.**

**Target definition CH-1.** Proposed Stratbox terms for conditional work, selection among declared alternatives, processing a collection and repeating a calculation. These guarantees apply inside a [combined request](08-Combining-analytical-goals.md) as well as to a single public action.

## Contents

1. Check what may vary.
2. Identify why one branch ran.
3. Keep repeated members distinct.
4. Tell completion from exhaustion.

## 1. What can change during work?

**CH-01 · Declared alternatives.** Identify the possible branches, their prerequisites, outputs, effects and bounds before the caller relies on the choice. A definition with an impossible reference, incompatible port or undeclared effect must fail its applicable structural check even if a sample would skip the branch. A valid option awaiting actual data has a different status. Show what remains to be decided and the limit on that decision.

**CH-02 · Controlling evidence.** Name the deciding fact, its occurrence, selected field or member, expected type and required qualifications. Apply the same rules as for [an analytical input](07-Inputs-outputs-and-required-checks.md). An accepted table can still lack authority for a particular decision. A field named eligible in a different issue cannot justify proceeding. If the choice affects the answer or an effect, preserve the permitted basis of that choice with the result.

## 2. Why was this action omitted?

**CH-03 · Conditional action.** Evaluate a condition in its applicable enclosing scope. Respect a required order of decisions. A definite false can exclude an action. A missing, ill-typed, withheld or unqualified control leaves the dependent choice unresolved unless an explicit safe treatment covers that case. Do not claim to have evaluated a later condition that was never reached.

| Expected control | Observation | Consequence |
| --- | --- | --- |
| Approved for release, a Boolean | False | Withhold the release under this condition |
| Approved for release, a Boolean | Integer zero | Invalid control |
| Number of unresolved rows, a count | Integer zero | The zero-count condition can pass |
| Number of unresolved rows, a count | Missing | A check requiring zero remains open |

**CH-04 · Selection among alternatives.** The controlling observation must describe the actual object sent to the selected method. Identify the selected case, applicable argument changes and omitted inputs. Require one unambiguous permitted choice under the stated precedence. If an archive inspected as a spreadsheet is replaced by another file, the earlier inspection cannot authorize reading the replacement as that spreadsheet. Reject or reconsider the changed input under [RV-06](10-Review-before-authorizing-work.md).

## 3. How many times was the item requested?

**CH-05 · Membership and order.** A collection request identifies its selection rule, order where material, membership cutoff, scope of repetition and treatment of duplicate values. Preserve each selected position, its bound input, corresponding output or failure and effect. Process a member only under the constraints of the authorized collection and the applicable member definition.

The three positions North, North, South can represent a monthly table, a second independent check on that table and a second territory. One North amount may appear twice under a shared-read permission. It cannot prove the second independent check. Two intended file transfers still require their own [effect evidence](14-Writes-and-repeated-attempts.md).

**CH-06 · Empty and incomplete collections.** Distinguish a known empty collection, an exhausted enumeration, an incomplete inventory, inaccessible members and a valid selection with no eligible value. Apply the declared minimum. Zero members can satisfy an inventory inquiry. They cannot deliver a required comparison of two territories. A limit reached after three items says nothing by itself about the fourth.

## 4. Did the calculation converge?

**CH-07 · Repeated calculation.** State the initial evidence, allowed changes, qualification of each successive state, stopping rule, test position, maximum passes and meaning of the final result. Each pass must use the intended predecessor. A pass cannot validate its own starting point by reporting success at its end. Preserve the final test and pass count, any unresolved earlier condition that affects reliance and the status of the last usable value.

**CH-08 · Finite limits.** Give bounds for collections, alternatives, repeated work and nested expansion, including when a caller may tighten a limit. Counts must be valid whole numbers in the permitted range. The treatment of a zero bound and whether the initial state can qualify without a pass must be explicit. A tighter limit cannot redefine convergence. Require a separate overall [work allowance](12-Work-limits-and-cost.md). Ten members with up to four passes each can require forty passes even if no member exceeds four.

If the criterion is a change strictly below 0.1, a final change of 0.1 on the fourth permitted pass gives exhaustion. A verified 0.09 can establish convergence on that pass if the final test is included. An unverified predecessor leaves the comparison open. A permitted estimate after exhaustion must disclose its status and limits.
