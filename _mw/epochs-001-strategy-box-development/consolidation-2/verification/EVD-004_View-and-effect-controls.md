# Controls for changing readers and incomplete answers

Producer evidence for the reconciliation of U, H and B. Use SRC-015 I23 and I27–33 at S and their original versions. The following comparisons are independent derivations of implications under stipulated assumptions. They share the original questions. They neither rerun a study nor establish an observation at an installation.

## Does exhausting the page prove a negative?

Hold a particular version fixed and place two ordered lists X and Y in one response. Let whole entries in X cost 4, 1 and entries in Y cost 2, 1. Assume four units of usable capacity after overhead, X before Y, a common requested start index, no splitting or skipping, at most two entries per list and explicit totals of two each.

| Page | Requested start | X indices returned | Y indices returned | First uncovered places after this read |
| --- | ---: | --- | --- | --- |
| A | 0 | 0 | None | X1, Y0 |
| B | 1 | 1 | 1 | Y0 |
| C on a separate permitted request with capacity 7 | 0 | 0, 1 | 0 | Neither, when read together with B on the same basis |

A and B suffice to demonstrate a gap despite ending both lists on B. In C the entries in X consume five units. Y0 takes the remaining two. The two X entries are repetitions. The known positions for Y now cover both indices. A single entry costing five units at capacity four would cause no progress from zero. It fits at five. The answer remains unresolved if no authorized alternative exists. Replacing the list between A and B or changing the visible population invalidates the combined proof. Completing every index still leaves open a lost field within one item.

Reconstructed the example by filling each list in order up to the remaining capacity and recording the exact indices. The packing shape at S can be inspected in `src/stratbox/sdk/machine_evidence.py` 40–73 and 216–242. The constants above describe a hypothetical response. No actual budget, serialized entry size or viability of a particular recovery request is inferred.

## What does an extra grant change?

IN-0092 lines 697–741 supplies a proposed decision table. Recounted as mutually exclusive predicates on the product of four transfer states, three notice states and five binary facts. Assume validated evidence, the original attempt, a settled old writer for authoritative absence and one currently trusted order. The bits indicate whether the retry still concerns that order, whether a repeat is safe and whether the caller can inquire, send or notify. A checked negative is stronger than an absent reply. Treat an unsent notice separately from a notice with unknown outcome.

| Predicate under the illustrative policy | Free inputs | States |
| --- | --- | ---: |
| Unknown transfer with inquiry | Three notice states and four bits | 48 |
| Confirmed transfer, unknown notice and inquiry | Four bits | 16 |
| Confirmed transfer and confirmed notice | Five bits | 32 |
| Confirmed transfer, unsent notice and authority to notify | Four bits | 16 |
| Absent transfer, unsent notice, matching order, safe repeat and authority to send | Inquiry and notification | 4 |
| No permitted action above | All remaining combinations | 268 |

The 384 tuples have at most one matching predicate. Counts reproduce by enumeration and by multiplying free dimensions in each row. Of the 96 unknown-transfer tuples, 48 permit sending as an isolated capability. None satisfies the repeat predicate. A rule with a receiver able to guarantee suppression of any duplicate under the same intent could have a different answer. A change of reader or restored account alone proves no such guarantee.

The comparison assumes no priority overrides, cross-request budget, authenticated transport implementation or measured frequencies. A previously confirmed notice with an absent transfer is not silently repaired by a new send. It requires separate reconciliation. A final judgment about delivery, business acceptance or the next participant is outside this model. Re-evaluate the tests if the possible observations, retained evidence, control over a writer, permissions or relied-on claim changes.
