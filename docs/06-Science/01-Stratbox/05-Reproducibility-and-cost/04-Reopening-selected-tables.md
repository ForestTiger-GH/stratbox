# Reopening selected tables

A colleague can open the same source file, recover the same visible rows and still fail to reproduce the calculation. **Reproduction depends on which representation supplied each input and which decision the reader is trying to repeat.** A retained copy can predate harmonisation, omit a qualification or preserve digits that a new reader silently converts.

The examples below compare explicit policies. They concern an analyst reopening a fixed choice. Where the analyst wants to choose again, the evidence needed to make that decision can be larger than the requested table.

## Contents

1. Decide whether an original can stand in for missing tables.
2. Recover the decision that kept a value out.
3. Identify the stage to which a saved reference points.
4. Test the numerical meaning of a successful round trip.
5. Calculate how much a comparison of selected tables actually covers.

## 1. Fallback to the original

Take one selected publication with three required table roles. A role identifies what a table supplies, such as a stock by region, a flow by region or the corresponding control totals. More than one physical table can compete for a role. Resolve representation and edition conflicts first. In the example a qualified calculation can take precedence for a role where that calculation is allowed. A rejected candidate for a role already filled by an eligible one does not block the role.

Classify each role after this choice.

- **Admitted** means a retained table can supply this role for the intended use.
- **Blocked** means a restriction remains unresolved for the role.
- **Absent** means no table was retained for this role and there is no block.

Assume that the exact original for the chosen byte edition is available and eligible for interpretation. Compare a policy with two safeguards. It uses the original as a whole when some tables are absent and no block remains. If any role remains blocked, it excludes the original from this fallback and keeps only the admitted tables. No other substitutes are available.

| Residual state | Assignments of the three roles | What reaches the reader |
| --- | ---: | --- |
| All admitted | 1 | Three retained tables |
| Some absent and none blocked | 7 | The original as one source |
| Some blocked and none admitted | 7 | No usable table |
| Both admitted and blocked | 12 | Admitted subset only |
| Total | 27 | All ordered assignments |

There are eight assignments using admitted and absent alone. Remove the all-admitted case to obtain seven. There are also eight using blocked and absent alone. Remove the all-absent case to obtain the other seven. The twelve remaining assignments contain both a block and an admission. For four roles the same reasoning gives 1, 15, 15 and 50 out of 81.

Consider an admitted stock, a blocked flow and absent control totals. The control totals remain unavailable even though they have no block of their own. A policy allowing separate fallback for each unblocked role could recover them. That policy needs evidence that the restriction on the flow permits reading the original and that mixing representations preserves the relevant controls. Partial usefulness of the stock alone supplies no such evidence.

When the original is unavailable and a table may have been partly converted, [identify which monthly amounts survive](09-Recovery-after-a-partial-conversion.md). An independent period total can settle the figures even when the last completed step is unknown.

## 2. A missing value that can reappear

The first edition of an issue contains X and Y. A later edition contains only X and replaces the whole issue. The later edition wins and Y is absent. A reader who needs just Y can save that absence and its grounds, including the scope of the replacement.

Now suppose the saved view retains the earlier Y as an alternative and only the candidates for the requested coordinate. The newer issue has no such candidate. Ranking only editions represented by those remaining candidates can select the old Y, even under the same nominal preference for the latest edition. An earlier absence has turned into an apparent number without any new publication.

Quoting the saved decision is sound while its identity and authority hold. For a fresh choice, recover the full comparison population or equivalent evidence of which issue governs Y, including its omission. A patch applying only to X or an earlier historical cutoff could legitimately leave the old Y in force. A newly preferred edition might also differ from the one used in the original calculation. Keep these questions separate when assessing a fallback.

## 3. The stage before harmonisation

Suppose a calculation starts with a native table D. The analyst can request harmonisation, called *alignment* in earlier descriptions. With that choice the calculation returns the transformed table A. Otherwise it returns D. A direct report, if requested, uses the returned table. Admission to Universe is a separate question. It requires full harmonisation for the declared target in either case.

Retention encodes D and ingestion takes a snapshot of D. A short reference names the retained representation where present, otherwise the ingested snapshot. A report has a separate reference. Assume all requested steps succeed and the four choices can be made independently.

| Harmonisation | Retention or ingestion | Report | Combinations | What the short reference identifies |
| --- | --- | --- | ---: | --- |
| Yes | Either or both | Optional | 6 | Input D, while the returned table is A |
| No | Either or both | Optional | 6 | D, also the returned stage |
| Either | Neither | Optional | 4 | No short reference |

For the first line there are three nonempty choices of storage effects and two choices for reporting. In six of the sixteen configurations the short reference and the returned table therefore concern different stages. This counts configurations, without assigning probabilities or implying that any particular system supports all of them.

If D contains 438 million and A expresses 0.438 billion, attaching the final label to the stored digits yields 438 billion. The exact stored number survived. Its interpretation changed by a factor of a thousand. The two forms can be reconciled if the conversion and units are known. Harmonisation that removed rows or joined territories can require the original table and reference version as well.

## 4. A number preserved as text

Consider an integral count of 9,007,199,254,740,993. A writer can preserve every digit by storing the integer as text. A text comparison can verify that the digits survived. An arithmetic reader might ignore text, parse an exact integer or convert it to a floating-point number.

For a binary representation with 53 significant bits, the adjacent representable integers at this magnitude are 9,007,199,254,740,992 and 9,007,199,254,740,994. The original is halfway between them. Nearest rounding with ties to an even final significand bit selects the lower value. Subtract the lower integer from the exact count and the result is one. Convert both to this format first and the difference becomes zero.

Fractions can lose a distinction even when both cells were numeric. The exact decimals 0.43800000000000001 and 0.438 differ by 0.00000000000000001. Rounding both to sixteen significant decimal digits gives the same value. A comparison performed only after this step cannot establish exact equality. Choose the numerical test for the intended calculation. Display precision may suffice for locating a table and fail for reconstructing a residual.

## 5. What full and single reads miss

A comparison of two ways of reading a workbook might test the complete workbook, then each role separately. Suppose six books have two roles, one has three, two have four and four have five. For a book of r roles there are 2^r − 1 nonempty subsets. Count only selections within one book and ignore order.

| Roles per book | Books | All nonempty selections | Full and single selections | Unexamined |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 6 | 18 | 18 | 0 |
| 3 | 1 | 7 | 4 | 3 |
| 4 | 2 | 30 | 10 | 20 |
| 5 | 4 | 124 | 24 | 100 |
| Total | 13 | 179 | 56 | 123 |

The 43 single reads and thirteen whole reads can agree while two roles conflict only when read together without a third. For example, each of two tables can carry its own units, while a combined view needs a conversion supplied by the third. Testing only the two extremes misses that combination. A proof that each role can be read independently and that composition adds no further condition could justify a smaller comparison.

A different exercise opens 17 publications containing 73 stored records. It chooses 55 native and nine derived references. Opening each of the 64 proves access to those references under the stated conditions. Comparing statuses, dates, methods and coverage adds evidence about the tested interpretation. The nine unselected records have no automatic disposition, and the 64 references cannot be credited against the 179 selections of the other exercise. Two readers using the same interpreter may still share an error. For a disputed cell recover the source role, units, edition and conversion by an independent route.
