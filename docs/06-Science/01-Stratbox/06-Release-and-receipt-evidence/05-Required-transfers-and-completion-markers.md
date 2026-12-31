# Required transfers and completion markers

**A confirmed transfer of an edition can leave an optional copy unresolved.** Conversely, the recipient can have every data file yet lack the one observation that establishes completion. The difference depends on what the sender undertook to deliver, how each transfer was identified and which event makes the set complete.

Consider a bulletin with a table A, a description of its units B and an optional chart C. The editor promises the first two at designated destinations. A separate collector may require a final marker naming the edition. Compare two explicit interpretations of this arrangement. The examples describe evidence for delivery. Statistical qualification of the bulletin and a person's decision to use it require other evidence.

## Contents

1. Recover the required members independently of the files that arrived.
2. Apply the tests for a decision without a marker.
3. Add a final marker and account for its possible outcomes.
4. Distinguish an inquiry from an operation that can write.
5. Check what follows for the person who opens the bulletin.

## 1. The promise before the transfer

Suppose an export drops the description B. A list made from the remaining files says A and C were sent. The receiving checklist, derived from that same list, can agree on two out of two. It cannot detect that the reader needs B to interpret the table. The original promise provides the comparison population.

For each member, fix the edition, content, purpose, destination and required effect. A reader may require that the named file be present with those bytes, or require proof that a particular replacement occurred. Finding the right bytes can settle the first question under an adequate observation. The same bytes might have been there before the attempt. A replacement conditional on the old edition needs evidence of the condition and the change.

Use four mutually exclusive observations in this example.

| Symbol | Evidence concerning one required or optional transfer |
| --- | --- |
| C | The specified effect is confirmed for this occurrence. |
| R | The attempt was definitively rejected with the relevant effect excluded. |
| U | The effect remains unknown, for example after a lost response. |
| N | The transfer is known to have been left unattempted. |

Triples below always follow the order table, description, chart. Thus the letter C in a triple means confirmation, including in the first two positions. A missing log entry alone cannot distinguish U from N. If a reply could concern another transfer, resolve its possible associations before relying on any of these labels. A conflict over the identity of the edition can defeat the entire comparison.

## 2. Completion without a marker

Assume a closed set of these three positions, valid attribution, no substitute for either required file and no outstanding condition beyond their delivery. Apply the first matching rule.

1. If both required files are confirmed, return **confirmed**.
2. Otherwise, if any member has an unknown effect, return **unknown**.
3. Otherwise, if any member is confirmed or unattempted, return **partial**.
4. The remaining case is **rejected**.

Here *partial* means that completion is outstanding with no unresolved attempt and no universal rejection. The rule deliberately includes work left to attempt. It can therefore describe NNN, with zero files delivered. A summary meant to report positive progress would need either a different label or the member counts.

CCU confirms this promise, even though the chart still needs attention. CUC gives unknown. If the editor instead requires table and chart, these decisions exchange places. Among 64 possible triples the choice between requiring B and requiring C changes six answers. The table must be confirmed. Exactly one other member must be confirmed. There are two ways to place that confirmation and three choices for the remaining label.

The full distribution follows from the precedence of the tests. Four triples confirm. Of 4³ − 3³ = 37 triples containing U, the first test has already settled CCU. That leaves 36 unknown. Only RRR is rejected, leaving 23 partial. A rule highlighting any uncertainty before declaring completion would move CCU to unknown. It could help an operator searching for unfinished business. It would hide the fact that the promised pair is already complete.

## 3. The final marker

Now suppose the collector requires a separate durable statement identifying the edition, its applicable membership and the completed transfers. The promise includes its publication. Attempt the marker only after A and B have been confirmed. Assume this attempt always gives one of C, R or U. A definitive failure before any attempt would require another branch.

Replace the first test by confirmation of the required files **and** the marker. In the uncertainty test include an unknown marker outcome. The other tests stay the same.

| Required files | Marker | Chart | Result |
| --- | --- | --- | --- |
| At least one lacks confirmation | Unattempted by rule | Any | Apply the earlier tests for an incomplete pair. |
| Both confirmed | Confirmed | Any | Confirmed |
| Both confirmed | Unknown | Any | Unknown |
| Both confirmed | Rejected | Unknown | Unknown |
| Both confirmed | Rejected | Confirmed, rejected or unattempted | Partial |

Four member triples now have three continuations apiece. The other 60 still have one. Among these 72 histories there are 4 confirmed, 41 unknown, 26 partial and 1 rejected. The increase of five unknown histories comes from the four lost marker replies and the one rejected marker with an unknown chart. This enumeration compares logical branches. The denominators differ and supply no estimate of the reliability of either arrangement.

Two distinctions matter in practice. Absence of the marker during a brief read can be consistent with a pending write. An old marker beside newly replaced contents can belong to a different edition. A marker provides evidence only under a rule that binds it to the correct set and protects the relevant reading interval. It cannot alone make several mutable files appear simultaneously.

## 4. An inquiry that changes the answer

Imagine the table and description are confirmed. The operator finds no recorded marker and selects an operation called “finish and report”. Compare two functions behind that phrase.

- A historical inquiry reads existing dispositions and can report that no adequate marker evidence is available.
- A completion operation may verify the edition and destination, create the missing marker and return a new receipt. A positive result could describe a change made during the inquiry itself.

Access to the first operation gives no permission to perform the second. Even the second needs a way to distinguish absence of a local record from an earlier write with a lost reply. A definitive recorded result for the exact same request may answer a replay. It cannot establish the state of a different destination or an amended edition.

A list of outcomes supplied by the caller is another possible source of confusion. An empty list need not imply empty destination records. A submitted confirmation for the wrong content contradicts the comparison basis. Silently counting it can manufacture success. Reconcile such a conflict before applying the table.

## 5. Evidence at the reader

Suppose the operator recovers the missing marker reply and the ruling becomes confirmed. The chart can still be unresolved. A second reader may have opened a shortcut to yesterday's table. The recipient may also have obtained the new A with an old B that expresses the unit in thousands instead of millions. Both files can open and the displayed figures can be identical. Their joint interpretation changes by a factor of a thousand.

To assess the reader's calculation, establish which members the reader actually used and whether they agreed on edition, scope and units at that time. A later observation of the right pair answers a different question. Preserve an earlier justified conclusion about delivery while reopening the part affected by a replacement, a changed promise or evidence of a conflicting receipt.

## Related reading

[Verifying a delivered edition](01-Verifying-a-delivered-edition.md) follows the content to a recipient. [Attribution of acknowledgements](../../06-Plugins/02-Provider-guarantees-and-limits/05-Attribution-of-acknowledgements.md) tests whether the replies can be assigned to these transfers in the first place.

[Coverage after successive omissions](07-Coverage-after-successive-omissions.md) tests what the reader can still verify when more than one stage permits a loss.
