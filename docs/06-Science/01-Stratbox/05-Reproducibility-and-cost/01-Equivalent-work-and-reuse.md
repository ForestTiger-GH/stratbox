# Equivalent work and reuse

Preparing a reusable result saves work only if enough **equivalent, permitted uses** occur while its premises remain valid. A faster answer can also be the old answer to a different question. First decide what must be reproduced, then compare the work of establishing it.

These are analytical cost models with invented units. They separate total work, time to the first useful answer, completion time and the cost of retaining evidence. They predict no particular machine's performance.

## Contents

1. Define the result whose cost is being compared.
2. Recover the dependencies of a successful or empty search.
3. Derive a break-even point and test it across revisions.
4. Calculate when sharing delays the first usable answer.
5. Distinguish reuse from another delivery or external action.

## 1. Equivalence of the requested service

Suppose a reader asks for the June balance for North. A retained report says 120. Reopening it might answer the whole question or almost none of it.

| Question | Evidence the reader needs | What equal numbers leave open |
| --- | --- | --- |
| Historical quotation | The particular issue, occurrence, definition, unit and qualifications | The newest release may repeat 120 after revising coverage. |
| Reproduction of a calculation | The selected inputs actually used, interpretation, method, rounding and output comparison rule | Different inputs can cancel. Rounding can hide a discrepancy. |
| Current selection | The eligible set at the requested time and the rule resolving alternatives | A new matching entry may make the earlier choice ambiguous. |
| Exact copy | The intended representation, scope, member set and actual delivered content | Two renderings can preserve a value and differ in a note or an omitted sheet. |
| Independent check | Grounds capable of detecting the relevant error | A second reader of the same prepared value can repeat a shared mistake. |

A quotation can be cheaper than a full recalculation. That is a valid advantage when the reader only needs the quotation. For a fair comparison hold fixed the requested population, allowable access, tolerated differences, decision on gaps and conflicts, required evidence and endpoint. Producing the first row in memory and delivering a verified complete report are different endpoints.

Exact byte equality may be too strong for a numerical comparison and too weak to establish a historical claim. A tolerance can be appropriate for a computed total. Apply it to the relevant quantity. Rounding each row before summing and rounding the final sum can give different answers even if every displayed input agrees.

## 2. Positive and negative dependencies

A search for North in an eligible region list finds one matching row, N1. A later edition changes none of N1's bytes. It adds N2 under another region with the same short name. The old result depended on the absence of a competitor. Testing only N1 would return an apparently valid unique match.

A search returning **no matches** has the same dependency. Its evidence is the rule and the complete extent searched, including the applicable classification, release boundary, filters and permission to see candidates. An empty visible subset establishes at most the result for that subset. A new alias can produce a match without changing a single data row.

Three approaches can justify different amounts of reuse.

| Approach | What supports it | What can defeat it |
| --- | --- | --- |
| Fixed historical selection | The needed issue and interpretation can still be established and accessed for the same purpose. | A surviving extract lost the note that disambiguated the unit. |
| Selective revalidation | A complete account of possible changes excludes all effects on this answer, including new candidates and control relations. | Looking only at the rows returned by the earlier calculation misses a newly eligible member. |
| Repeat the selection | The applicable extent can be searched and evaluated afresh. | An incomplete current history still cannot establish which releases were available in the past. |

An integrity check on a container can succeed after a value changes. Even an exact comparison with a prior copy settles the identity of the bytes actually checked. If an input was replaced between checking and consuming it, that comparison may describe the wrong bytes. Where continuity cannot be established, qualify the result or repeat the relevant work on a recoverable basis.

## 3. Cost over a valid interval

Let a complete evaluation cost s per request. A second route pays b once for preparation and r for each lookup, including checks required for that use. Assume additive, nonnegative work and n positive requests before the prepared result expires. The second route saves work precisely when

```text
b + nr < ns
```

For s greater than r, n must be strictly greater than b/(s − r). With whole requests the first saving occurs one request above the integer part of that quotient. If r is at least s there is no strict saving on this model.

| Case | Preparation | Repeated work | Result |
| --- | ---: | ---: | --- |
| Valid selection, five requests | 30 + 5 × 2 = 40 | 5 × 8 = 40 | Tie |
| Same selection, six requests | 30 + 6 × 2 = 42 | 6 × 8 = 48 | Saving of 6 |
| Extra verification costs 3 per lookup | 30 + 10 × 5 = 80 | 10 × 8 = 80 | First saving at 11 |
| Two different selections, four requests each | 2 × (30 + 4 × 2) = 76 | 8 × 8 = 64 | Extra cost of 12 |

Pooling the eight requests in the last row under one setup would give 46. That is defensible only if one preparation covers both selections, including their distinct validity checks. If a repair preserves part of the preparation, charge what actually has to be renewed and the cost of proving the rest reusable. Count retained storage, refresh, permission checks and disposal where material. If these cannot reasonably be expressed in one unit, compare them separately.

Averages can hide the relevant distribution. One hundred requests against one stable issue and one request against each of a hundred independent issues place very different demands on preparation. A claim about expected savings needs evidence of how often the same valid work recurs.

## 4. Time to a usable result

One worker serves two queries. Each needs four seconds of reading and one of calculation. With independent reads in sequence, answers arrive at seconds 5 and 10. A common read followed by both calculations costs six worker-seconds. If neither answer is usable until a joint check at the end, both become usable at second 6, assuming negligible check time. Total work falls while the first answer arrives later.

Separate acceptance could restore an answer at second 5 if its completeness and validity were independent of the second calculation. A shared denominator checked only after both parts arrive prevents that shortcut. With two unrestricted workers and independent simultaneous reads, both original answers could arrive at second 5 at a combined cost of ten worker-seconds. Overlapping waits occupy the same wall-clock interval.

Compare the first **qualified** answer, time for all answers, total resource use and peak demand separately. Fewer reads can coexist with more elapsed time if joining, checking, waiting or retaining the results adds work elsewhere.

## 5. Reuse across readers and effects

One computed amount can serve two readers while each still needs a separate decision about what may be shown. Even evidence proving completeness for the first reader may reveal excluded material to the second. If sharing crosses a forbidden boundary, no work saving makes that variant admissible.

A reader who stops waiting can leave another valid use of the same calculation in progress. Conversely, finishing the calculation says nothing about whether an earlier delivery reached its destination. Reusing the amount, retrieving a past receipt and initiating another delivery answer different questions. Charge for the evidence and effects each comparison requires. When the status of an earlier action is unknown, its repetition may change the world a second time.

## Related articles

- [Information available at a cutoff](../02-Publication-and-vintage-evidence/01-Information-available-at-a-cutoff.md)
- [Verifying a delivered edition](../06-Release-and-receipt-evidence/01-Verifying-a-delivered-edition.md)
- [File checks under a shared budget](08-File-checks-under-a-shared-budget.md)
- [Compare paired changes and median waits](10-Comparing-time-to-a-usable-result.md)
