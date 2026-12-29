# Can a discarded value win again under the same rule?

Work 10, boundary check between SYN-001 V and O. Bind the layers in coverage/SRC-012 V17 and SYN-011 §3 at `a7c6091bfe950f0ac18a7d4d0842e872780ce63b` to IN-0086 374–388. Use sources/SRC-003 and 005 for IN-0078 82–116, 396–418, 552–581 and IN-0077 122–150, 752–800. The pair from November proposes selection, member evidence and revision handling. The later study reports a whole-issue example. Only the following question and direct static controls are added here. Does the example survive narrowing and repeating the choice? The controls do not establish a deployed failure.

## 1. Distinguish the three operations

An issue first contains X and Y. Its later edition contains X alone and replaces the whole issue. Both revisions are eligible with unambiguous publisher order. The caller requires Y. Consider three readings.

| Reading | Result about Y | Ground |
| --- | --- | --- |
| Resolve the full issue and inspect the answer | Absent | The later edition wins even though it has no row for Y. |
| Keep the decision about Y, including its absence, without resolving again | Absent | Old evidence for Y can still explain what was lost. |
| Choose again among editions represented by candidates for Y alone | Earlier value | The only candidate still carrying a row belongs to the earlier edition. The rule has lost its comparison population. |

With a patch to X the last number could be valid. With an earlier cutoff excluding the replacement it could also be valid. Neither condition holds in the example. Keeping only the visible subset without the independent expectation for Y can erase the question entirely.

## 2. Why the distinction matters to the current reading

Use S `8dd5bc5f7c5713098bc08dd3e28b17742758e59e`, under src/stratbox/shared/data unless otherwise indicated. Compare tests/core_target/test_temporal_revision_selection.py 78–92 with tests/core_target/test_history_evidence.py 117–139 and 217–224. In the first example the new issue contains A and omits B. The last example preserves a missing expected coordinate when no old candidate for it exists. Neither is the composition below.

1. For the first comparison take the former example's order, scope and inputs, naming A as X and B as Y. Under history/policy.py 15–36 and 92–116 and history/revisions.py 87–121, an issue-level choice first admits candidates under the cut, then keeps candidates of the winning revision. At 115–171 the Y decision is unavailable, the older evidence remains among alternatives and the active scope still includes Y. No patch applies.
2. Select metric Y and specify its exact observation key in the expected members of that query. The two inputs serve different purposes under selection.py 470–530, 553–565 and 593–623. With no visible Y, history/selection.py 15–39 still includes Y in the active set. Its old candidate survives by coordinate. No X candidate survives. The selected candidates remain empty and the old one remains ineligible. Membership and original member descriptions can survive while the candidate population changes.
3. Consider presenting just that selected view for a new resolution under the same policy. In history/validation.py 25–49 an empty visible result matches the empty set of representatives. This branch checks the view, labels and semantics. The membership check at history/membership.py 51–104 checks each retained candidate against member coordinates and requires complete decisions for the retained candidates. It does not require the converse that all member coordinates have candidates. The code in history/ledger.py 87–100, 152–178 takes the union of candidates, preserving this subset. The next cut in history/revisions.py 87–121 considers those candidates afresh. With one old Y and no new X there is just one represented revision for that issue. The unique remaining Y wins. A member description for the new revision is insufficient to enter the ranking. Recomputing a selection assessment at history/ledger.py 181–218 cannot independently prove this issue choice.

This is a counterexample to treating candidate-based reselection on every narrowed view as equivalent to full resolution followed by projection. It uses no changed dates, forged metadata or newly introduced rows. Retaining full alternatives for Y preserves historical detail but cannot restore an omitted cross-coordinate dependency. The ordinary operation at src/stratbox/actions/operations/records/selection/history.py 12–33 and _history.py 8–13 resolves before selecting when supplied with complete inputs. No assertion about a complete command succeeding with a projected operand follows. Admission by an upstream contract, later validation, independent coverage or a requirement to reopen the entire issue could prevent downstream reliance. No product, tests or notebook executed.

## 3. Exhaustive finite challenge

Let U contain n coordinates. Let A and B be the nonempty sets present in the earlier and later versions, and Q the nonempty requested set. There is one qualified number per present coordinate. Both candidates and missing expectations within Q survive projection, with values from the same edition wherever both procedures select it. Compare B intersect Q with the first nonempty intersection of Q with B, then A, or empty if neither. The results differ exactly when B misses Q entirely and A meets it. Whenever any winning candidate remains, the issue comparison still sees that winner.

For k requested coordinates choose Q in C(n,k) ways. There are 2^(n−k) − 1 nonempty choices of B outside Q and 2^n − 2^(n−k) choices of A intersecting Q. Summing the product gives 6^n − 5^n − 4^n + 3^n. Equivalently, on each coordinate permit all six combinations with B and Q disjoint. Subtract 5^n triples without any A and Q coincidence and 4^n with B always absent. Restore 3^n satisfying both exclusions. The empty Q contributes zero.

| n | Ordered nonempty triples | Different answers | Earlier positions recovered across differences |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 0 | 0 |
| 2 | 27 | 4 | 4 |
| 3 | 343 | 54 | 60 |
| 4 | 3,375 | 496 | 608 |
| 5 | 29,791 | 3,870 | 5,200 |
| 6 | 250,047 | 27,664 | 40,512 |

I enumerated every triple by independent subset masks, compared both results, then counted the disagreements separately by requested size and number of old positions. For n = 3 the requests of size one account for 36 and those of size two for 18. Of the 54 differences, 48 recover one earlier value and six recover two. To check the last column analytically mark one coordinate in both A and Q. This excludes B there and leaves six choices at each other coordinate, with the four choices having B absent everywhere to remove. Hence n times (6^(n−1) − 4^(n−1)). The enumeration weights possibilities equally for checking. It provides no frequency estimate.

A sufficient alternative for this narrow model is an independently retained binding of the winning issue and its applicability to the requested position, including evidence of absence. The selected data need not include the unrelated numeric X for that purpose. A different cutoff, loss of eligibility, ambiguity, a patch, restrictions on learning that an issue exists, a missing candidate at the initial comparison or an unverified assumption that a whole issue was inspected all require reassessment. Keep exact historical reproduction distinct from an explicitly fresh decision. Carry this limitation into the comparison of the two processing accounts, the selection and reopening readings and any later decision on projected histories.
