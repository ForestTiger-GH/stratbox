# Evidence for using a table in another calculation

**A table can be sufficient to quote a result and insufficient to calculate with it.** First ask which distinctions survive in the table and its companions. Then ask whether any one permitted method accepts that evidence for the intended purpose. These questions can have different answers even when the file opens correctly, the total agrees and the original source is still available.

Consider a report showing 12 service points per 100,000 residents. A reader wants to reproduce the rate, a second wants to pool it with another area and a third wants to check the number of sites of each kind. The following examples derive the limits of those uses under stated assumptions. They describe analytical evidence independently of storage layout or installed tools.

## Contents

1. Identify the claims carried by a source, a table and a product.
2. Recover meaning after losing an original or a companion.
3. Test whether one complete alternative can use the available evidence.
4. Distinguish a projection from a calculation and a new observation.
5. Check independence when a result becomes another input.
6. Reassess the earliest affected interpretation after a change.

## 1. Logical positions in an analysis

A **position** describes what an object contributes at a boundary. A **port** is the named place where a particular operation expects or supplies that object. The position helps a reader find candidate material. The port gives the question to ask of that material. The same file can play different roles in successive operations.

| Position | Question about the evidence | What could defeat the next inference? |
| --- | --- | --- |
| External | What was listed, supplied, requested, offered or acknowledged across the boundary? | A listing may persist after the material disappears. An offer may expire without being read. |
| Originals | Which source issue and exact material entered the analysis? | An operation can borrow bytes without leaving a recoverable original. Another retrieval from the same address can return a correction. |
| Readables | Which rendition or transcription can a person inspect, and where does it correspond to the source? | A reviewed passage may omit a footnote. A readable publication prepared from a checked document has a different basis from a transcription of a scan. |
| Records | What observations or calculations are asserted for which coordinates, with what status and evidence? | A source count and a count inferred from a ratio can share a column name and value. |
| Universe | Under which model, dictionaries, rules and population were facts admitted, disputed or derived? | A selected slice may omit rejected candidates, unmatched areas and the very relationships a second model needs. |
| Wiki | Which edition, view or set of files was prepared for the reader? | Rounding can hide the distinction between two inputs. Preparation can finish before delivery. |

The positions distinguish kinds of claims. They convey no ranking of quality. A legible original can contain an error. A derived record can faithfully expose a correction with stronger support than a printed figure. A highly polished report can omit precisely the fields needed to examine that correction.

For example, a single source can yield an original retained for inspection, observations interpreted directly from the source and a rendition produced only for human review. A control on the interpretation may require the reviewer to inspect the rendition. When the control is absent and the source is unambiguous, the same observation might be derived without ever producing a rendition. Both histories can end with an identical table. Its directory alone cannot identify the intervening checks.

## 2. Recoverable distinctions

A useful test for lost information is to construct **two possible originals consistent with everything that remains**. If they give different answers to the question, that evidence does not determine the answer. When a companion is supplied, repeat the test with its contents and its connection to the surviving table held fixed.

### 2.1. Physical rows and accepted amounts

Suppose a source stores codes as text, amounts in fixed-width fields and a separate deletion flag. Only active rows enter the total. The example uses exact decimal amounts in the same unit.

| Code | Amount as stored | Row status |
| --- | --- | --- |
| 001 | 0001.20 | Active |
| 002 | 0002.30 | Deleted |

A transcription that keeps both amounts and drops the flags is compatible with totals of 1.20 and 3.50, among others. A projection that keeps only active rows can give the correct 1.20. That projection cannot distinguish deletion of the second row from an original that never contained it. If leading zeros disappear, even the active code may become ambiguous in a scheme that distinguishes `001` from `1`.

To replay the physical table, the reader may need the ordered fields, original tokens or a reversible encoding, row order, flags and a way to match this description to these bytes. A description from a different revision can be perfectly readable and wrong for the table. Reconstructing the table still leaves other archive members and the original packaging unproved.

### 2.2. Interpretation and review

The line `001,12` can denote twelve sites in area 001 or a rate of twelve for the same area. A descriptor can settle the unit, code scheme, period, missing-value conventions and method. If the date is supplied only by the descriptor, two otherwise valid descriptions can fit the same undated bytes. Evidence of which issue the sender supplied still matters.

A review of difficult text has a similar boundary. To justify reading a figure as 12, identify the exact rendition, the source region, the disputed passage and the review decision. A name in a review field alone leaves the identity and authority of the reviewer open. Anchors for lines 1–8 and 10–14 do not account for line 9. If line 9 defines the population, the numeral can be legible while its proposed use remains unsupported. A later edit to that passage requires asking which part of the earlier review still applies.

A separately verified mapping can supply the area definition missing from the compact row. An area label alone cannot establish that the same definition applied on the reporting date. Moving the table and descriptor together may preserve interpretation without transferring the original reader's access rights, receipt history or set of competing revisions.

## 3. Admission by one complete alternative

Suppose an operation produces an allocation table. Its inputs include a count, a population and the mapping that relates the areas. It also needs a permitted method and a way to pass the accepted result to the next reader. Check each alternative from entrance through output, including controls and effects.

| Alternative | Acceptable input | Permitted outcome | Result for a request to save an allocation |
| --- | --- | --- | --- |
| A · Interactive calculation | Supplied table with an identified local dictionary and the matching population | Display in the current session only | The available inputs qualify. A durable copy is outside the permission. |
| B · Retained calculation | Verified source observations, an approved mapping edition and a matched population | Save the result with its evidence | The mapping cannot be established from the supplied local label. |

The reader has found a way to read and a way to save. Neither alternative can complete this request. A third, authorized conversion would need to establish the mapping and the right to retain its output. Merely connecting A's output to B cannot supply either. If the approved mapping and the required source evidence are later available, B may become usable. If only a display was requested, A may already suffice.

This example separates three negative findings. A transformation can be meaningful without an available interpreter. An existing interpreter may reject the particular combination of inputs. An otherwise successful call may leave the control for the next use unresolved. A search that stops at a resource limit cannot decide whether a further admissible alternative exists.

A scale conversion can succeed while the next consumer still lacks a required control. Dividing 1,250.5 million by 1,000 gives 1.2505 billion. The arithmetic proves the conversion. A consumer requiring an identified source occurrence can still refuse a value whose origin cannot be matched. Adding a syntactically valid label would leave the missing connection unresolved.

## 4. A projection, a derivation and a source assertion

Assume a single reference date, the same territory, two disjoint kinds of service points, complete enumerations and an exact positive population of 250,000. The counts are 10 and 20. The rate per 100,000 is

$$
r = 100{,}000 \frac{10+20}{250{,}000} = 12.
$$

Three tables can now carry the value 12.

| Table | What produced the row | What the row can establish with the stated evidence |
| --- | --- | --- |
| T1 · Projection | Select an existing rate from a fixed integrated snapshot. | The selected model contained the rate for that query and scope. No new measurement occurred. |
| T2 · Derivation | Select the two counts and population from a qualified snapshot and compute the rate. | The named calculation produced 12 from those parents under the stated assumptions. |
| T3 · Reported figure | A source separately reports 12. | The source asserted 12. Establish how the source obtained it before treating it as independent corroboration. |

A table leaving a model can therefore be useful as input to another calculation. Storing T2 alongside source records cannot turn it into T3. A rule forbidding any table to return from an integrated model would also exclude T2. A rule protecting the authority of native observations could admit T2 as a derivation while refusing to substitute it for its own parents. An extract that also carries a separately retained original is a further case. Its original status depends on the preserved source evidence.

For a reproducible T2, compare exact parent occurrences and roles, inclusion and exclusion rules, applicable mappings, the method actually used, effective parameters, output unit and precision, coverage and unresolved controls. A different method label can accompany identical arithmetic. Two methods can also agree on a single input. A second example where the formulas differ, or direct evidence of the computation, is needed to distinguish them.

## 5. Shared ancestry and double counting

With the exact rate 12 and a known population of 250,000, the combined count is 30. There are 31 nonnegative integer pairs adding to 30. Both (10, 20) and (11, 19) fit. With an unknown population even the combined count is ambiguous. A total of 60 for 500,000 residents gives the same rate. Rounding weakens the inverse further.

Suppose a second model takes the original 30 and also reconstructs 30 from the rate and its population. Adding them on the same perimeter gives 60, or 24 per 100,000. The extra 12 arose solely from following the same sites twice. The two tables can have different names, producers and issue identifiers and still repeat every observation.

Sharing a parent can also be correct. The two disjoint counts contribute 4 and 8 per 100,000 **of the same population**. Their sum is 12. An error in the common population affects both components together. In contrast, for two disjoint territories with different populations, pooling requires the two counts and the sum of the two populations. Adding their local rates directly would change the question.

Trace the parent relation between particular occurrences. A later model can use a rate from an earlier fixed snapshot without a cycle. If the rate depends on the very total it is now being used to prove, following the references around the loop provides no independent evidence. A system of simultaneous equations would require its own argument for existence, uniqueness and interpretation. Even a chain with no cycle can end at two copies of one source.

## 6. The first affected interpretation

To assess a correction, find the earliest selection or interpretation that used the changed premise. Follow its consequences until the properties needed by each consumer have been re-established. Check dependencies on absence and uniqueness as well as the inputs that were actually read.

| Change | First question to reopen | A narrower use that can survive |
| --- | --- | --- |
| A membership rule changes without a new file | Did a previously excluded area become required? | A quotation for the old population can remain accurate. |
| A dictionary changes | Did decoding, matching or only a display label use that edition? | A change confined to display can leave the calculation intact, provided it cannot change selection or ordering. |
| Two counts change from (10, 20) to (11, 19) | Did the request require the components or only their sum? | The total remains 30 on the same basis. Its support now includes different parents. |
| A visible copy disappears | Does an authorized, verified member of that edition remain accessible? | Restoring an identical copy can recover representation. Recalculation with newer inputs cannot prove the contents of the old copy. |
| A permission expires | Which reading, transfer or retention depended on it? | A past delivery can remain a historical fact while another transfer is forbidden. |

Keeping every representation can increase storage, verification cost and exposure. Keeping only the rate loses the component check. The useful boundary depends on which claims must remain examinable, by whom and for how long. If the change cannot be bounded, the earlier quotation may still be supportable while the proposed new calculation remains open.

## Related reading

- [Observation identity and use](../01-Economic-measurement/02-Observation-identity-and-use.md)
- [Population and weighting](../03-Comparability-and-geography/01-Populations-weights-and-boundaries.md)
- [Evidence that a request is complete](../08-Goals-and-result-evidence/01-Completion-of-a-request.md)
