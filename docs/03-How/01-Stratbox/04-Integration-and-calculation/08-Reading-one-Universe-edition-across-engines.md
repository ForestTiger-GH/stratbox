# Reading one Universe edition across engines

**Fix the economic selection before choosing the reader.** Two engines can return the same sum and still disagree on which facts they selected, which checks passed and whether the next page is safe to use.

**Target Stratbox procedure.** Apply in a notebook, direct program or application using an [identified logical edition](07-Admitting-a-Universe-edition.md). Require equivalent evidence for the actual question. No particular database is assumed.

## Contents

1. Bind the question to the edition.
2. Select an eligible execution engine.
3. Compare the selected observations.
4. Check arithmetic before accepting the total.
5. Resume after an interruption or engine change.

## 1. Which question is fixed?

**A1 · Resolve the selection.** For [UE-05](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/03-Harmonised-Universe-editions.md#3-what-the-query-must-preserve) record the requested edition or the rule that selects it, then bind the actual edition resolved under the applicable cutoff. Identify the question, output membership, scope, dimensions, origins, roles, predicates, period rules, method, numerical terms, expected order and required evidence. Preserve the difference between a date contained in the display and a complete interval needed by the method. Include supporting periods and shared controls.

Keep the accepted selection apart from local store names, session handles and page settings. A second analyst can need a different local reference to the same edition. Verify the correspondence before comparing any amounts. If the task is a new request for the latest eligible edition, resolve it anew and expose a change.

## 2. Can the proposed reader perform it?

**A2 · Check capability before cost.** For each authorized engine require access to this representation and the ability to preserve identity, multiplicity, value states, calculation semantics, controls, order and proof. Include temporary storage, result extent and any authorized transfer in the resource check. If a required engine fails, report that requirement unsatisfied. For a freely selectable reader choose only among eligible alternatives. Identify the one used and any permitted fallback.

A narrow extract may support the values while omitting a required check of another month. A fast reader returning only a sum cannot satisfy an order for source occurrences. If none qualifies, preserve the fixed question and disclose the missing ability. Obtain separate authority before moving material or changing a fixed execution requirement.

## 3. What did each engine count?

**A3 · Compare the contribution sets.** Under [UE-06](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/03-Harmonised-Universe-editions.md#3-what-the-query-must-preserve) match typed identities and occurrences in each required role, including multiplicity, disputed or absent states, qualification and permitted evidence. For an ordered result compare positions as well. Use independent expected membership. Investigate missing and excess occurrences in both directions before comparing the numbers.

| Month | Published total | First component | Second component |
| --- | ---: | ---: | ---: |
| January | 10 | 6 | 4 |
| February | 12 | 7 | 5 |
| March | 8 | 3 | 5 |

Assume exact millions and disjoint months. The three published totals give 30. Substituting February's two components also gives 30, but changes the requested role and membership. A decomposition check requires all nine positions. Summing all nine gives 60 by counting the same activity twice. A reader substituting a single equally valued component for a total can even preserve the row count. The role check still fails.

## 4. Can a zero discrepancy conceal arithmetic loss?

**A4 · Validate the numerical path.** Preserve scale, precision, intermediate range, conversion order, treatment of non-finite quantities, tie rule and rounding stage. Check intermediate and individual returned quantities before any aggregate. With exact division by two, 5 and −5 must give 2.5 and −2.5. Truncating them to 2 and −2 leaves the sum zero. A narrow intermediate type can also overflow before cancellation. Refuse an unsupported operation or indeterminate numerical convention. A different permitted reader must satisfy the original terms.

## 5. What can be resumed safely?

**A5 · Prove coverage across pages.** Under [UE-07](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/03-Harmonised-Universe-editions.md#3-what-the-query-must-preserve) bind continuation to the edition, actual selection, applicable visibility, proven order or exact membership already returned and any reader-specific assumptions. Establish a complete order with an occurrence tie breaker, retain the exact order for the traversal, or reconcile required membership and multiplicities independently where order is immaterial.

For four distinct observations A, B, C and D with identical display keys and amounts, read A and B first. After a reader change, a new full order A, C, B, D gives B and D when skipping two. Four values and the correct sum conceal a repeated B and missing C. Reject the complete answer.

At an interruption keep the confirmed part with its limits. Validate the existing continuation before another call. If the engine, order, rights or edition changed and continuity cannot be established, restart the affected selection under valid authority. A transport page size can change only if its continuation assumptions remain satisfied or the traversal restarts. Never concatenate unverified pages. Confirm exhaustion against expected membership and controls before reporting a complete result.

For a new session distinguish a retained answer from the evidence to repeat it. Use [the edition and decision inquiry](../06-Edition-and-delivery/10-Publishing-and-recovering-a-Universe-edition.md) before relying on an uncertain shared replacement.

**FIXED.** Selection, required evidence and numerical rules survive reader choice. A changed grant can block an otherwise exact replay.

**BOUNDED_OPEN.** The caller may require one eligible engine or permit several. The operator can change paging or evaluation location within those grants. Test with tied keys, changed access, missing controls and exact signed halves. Withhold an equivalence claim where only the displayed totals agree.
